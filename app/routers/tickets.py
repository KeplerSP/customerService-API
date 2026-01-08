from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import select, func, text  # Construir queries
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

# Database Conexion
from app.deps import get_db

# Models
from app.models.ticket import Ticket
from app.models.ticket_rating import TicketRating
from app.models.ticket_activity import TicketActivity
from app.models.category import TicketCategory
from app.models.customer import Customer
from app.models.agent import Agent

# Schemas
from app.schemas.ticket import (
    TicketStatus,   # Enum
    TicketPriority,  # Enum
    TicketCreate,
    TicketRead,
    TicketListResponse,
)
from app.schemas.ticket_rating import TicketRatingCreate, TicketRatingRead

# Agrupar endpoints
router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"]
)


def log_activity(
    *,
    db: Session,
    ticket_id: int,
    agent_id: int | None,
    action_type: str
):
    """
    Registrar actividades importantes: Creación, asignación, resolución y cerrado de tickets
    """

    activity = TicketActivity(
        ticket_id=ticket_id,
        agent_id=agent_id,
        action_type=action_type
    )
    db.add(activity)


@router.post("/", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db)
):
    """
    Crear ticket
    """
    # Revisamos categoria
    category = db.get(TicketCategory, ticket_data.category_id)
    if not category:
        raise HTTPException(404, "Category not found")

    # Revisamos id del cliente
    customer = db.get(Customer, ticket_data.customer_id)
    if not customer:
        raise HTTPException(404, "Customer not found")

    # Creamos el ticket
    ticket = Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
        priority=ticket_data.priority,
        status=ticket_data.status,
        category_id=ticket_data.category_id,
        customer_id=ticket_data.customer_id
    )

    db.add(ticket)  # iniciar transacción
    db.flush()  # insert sin commit

    # Creamos un log para el ticket creado
    activity = TicketActivity(
        ticket_id=ticket.id,
        agent_id=None,
        action_type="created"
    )
    db.add(activity)

    db.commit()  # confirmar transacción

    # Refresh para cargar created_at
    db.refresh(ticket)  # f5

    return ticket


@router.get("/", response_model=TicketListResponse)
def list_tickets(
    status: TicketStatus | None = Query(None),
    priority: TicketPriority | None = Query(None),
    category_id: int | None = Query(None),
    customer_id: int | None = Query(None),
    agent_id: int | None = Query(None),
    db: Session = Depends(get_db)
):
    """
    Obtener todos los tickets 
    """
    base_query = select(Ticket)

    # total sin filtros
    total_tickets = db.scalar(
        select(func.count()).select_from(Ticket)
    )

    # filtros
    if status:
        base_query = base_query.where(Ticket.status == status)

    if priority:
        base_query = base_query.where(Ticket.priority == priority)

    if category_id:
        base_query = base_query.where(Ticket.category_id == category_id)

    if customer_id:
        base_query = base_query.where(Ticket.customer_id == customer_id)

    if agent_id:
        base_query = base_query.where(Ticket.resolver_agent_id == agent_id)

    tickets = db.scalars(base_query).all()

    return {
        "meta": {
            "total_tickets": total_tickets,
            "returned_tickets": len(tickets),
        },
        "filters": {
            "status": status,
            "priority": priority,
            "category_id": category_id,
            "customer_id": customer_id,
            "agent_id": agent_id,
        },
        "data": tickets,
    }


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtener un ticket por su id
    """
    ticket = db.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(404, "Ticket not found")

    return ticket


@router.put("/{ticket_id}/assign", response_model=TicketRead)
def assign_agent(
    ticket_id: int,
    agent_id: int,
    db: Session = Depends(get_db)
):
    """
    Asignar ticket a un agente
    """
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")

    if ticket.status in (TicketStatus.resolved, TicketStatus.closed):
        raise HTTPException(400, "Cannot assign a resolved or closed ticket")

    agent = db.get(Agent, agent_id)
    if not agent or not agent.active:
        raise HTTPException(400, "Invalid or inactive agent")

    ticket.resolver_agent_id = agent_id
    ticket.status = TicketStatus.in_progress

    # Creamos un log por asignación
    log_activity(
        db=db,
        ticket_id=ticket.id,
        agent_id=agent_id,
        action_type="assigned"
    )

    db.commit()
    db.refresh(ticket)

    return ticket


@router.put("/{ticket_id}/resolve", response_model=TicketRead)
def resolve_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    """
    Marcar un ticket como resuelto
    """

    # Solo el creador del ticket debe poder marcarlo

    ticket = db.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(404, "Ticket not found")

    if not ticket.resolver_agent_id:
        raise HTTPException(400, "Ticket has no assigned agent")

    if ticket.status == TicketStatus.resolved:
        raise HTTPException(400, "Ticket already resolved")

    if ticket.status == TicketStatus.closed:
        raise HTTPException(400, "Ticket already closed")

    ticket.status = TicketStatus.resolved
    # ticket.resolved_at = datetime.now(timezone.utc)
    ticket.resolved_at = text("CURRENT_TIMESTAMP")

    # Creamos un log por resolución de ticket
    log_activity(
        db=db,
        ticket_id=ticket.id,
        agent_id=ticket.resolver_agent_id,
        action_type=TicketStatus.resolved
    )

    db.commit()
    db.refresh(ticket)

    return ticket


@router.post("/{ticket_id}/rating", response_model=TicketRatingRead, status_code=status.HTTP_201_CREATED)
def rate_ticket(
    ticket_id: int,
    rating_data: TicketRatingCreate,
    db: Session = Depends(get_db)
):
    """
    Calificar un ticket resuelto
    """
    if rating_data.score < 1 or rating_data.score > 5:
        raise HTTPException(400, "Score must be between 1 and 5")

    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")

    if ticket.status not in (TicketStatus.resolved, TicketStatus.closed):
        raise HTTPException(400, "Ticket not resolved yet")

    exists = db.scalar(
        select(TicketRating.id).where(TicketRating.ticket_id == ticket_id)
    )

    if exists:
        raise HTTPException(400, "Ticket already rated")

    rating = TicketRating(
        ticket_id=ticket_id,
        score=rating_data.score,
        comment=rating_data.comment
    )

    db.add(rating)
    db.commit()
    db.refresh(rating)

    return rating


@router.put("/{ticket_id}/close", response_model=TicketRead)
def close_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    """
    Marcar un ticket resuelto como cerrado
    """
    # SOLO LO PUEDE CERRAR EL QUE RESOLVIO EL TICKET

    ticket = db.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(404, "Ticket not found")

    if ticket.status != TicketStatus.resolved:
        raise HTTPException(400, "Only resolved tickets can be closed")

    ticket.status = TicketStatus.closed

    # Creamos un log por ticket cerrado
    log_activity(
        db=db,
        ticket_id=ticket.id,
        agent_id=ticket.resolver_agent_id,
        action_type="closed"
    )

    db.commit()
    db.refresh(ticket)

    return ticket
