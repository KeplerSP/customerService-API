from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import select, func, text  # Construir queries
from sqlalchemy.orm import Session

# Database Conexion
from app.deps import get_db, get_current_user, require_agent, require_customer

# Models
from app.models.ticket import Ticket
from app.models.ticket_rating import TicketRating
from app.models.ticket_activity import TicketActivity
from app.models.category import TicketCategory
from app.models.customer import Customer
from app.models.agent import Agent
from app.models.user import User

# Schemas
from app.schemas.ticket import (
    TicketStatus,   # Enum
    TicketPriority,  # Enum
    TicketCreate,
    TicketRead,
    TicketListResponse,
)
from app.schemas.user import UserRole
from app.schemas.ticket_rating import TicketRatingCreate, TicketRatingRead

# Agrupar endpoints
router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"]
)


def ensure_ticket_owner(ticket: Ticket, user: User):
    """
    Verificar si la peticion es hecha por el creador del ticket
    """
    if ticket.customer_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the owner of this ticket"
        )


def ensure_assigned_agent(ticket: Ticket, user: User):
    """
    Verificar si la peticion es hecha por el agente asignado al ticket
    """
    if ticket.resolver_agent_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the assigned agent"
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
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Crear ticket (solo clientes)
    """
    # Revisamos categoria
    category = db.get(TicketCategory, ticket_data.category_id)
    if not category:
        raise HTTPException(404, "Category not found")

    # Creamos el ticket
    ticket = Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
        priority=ticket_data.priority,
        status=TicketStatus.open,
        category_id=ticket_data.category_id,
        customer_id=current_user.id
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
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener todos los tickets 
    """
    base_query = select(Ticket)

    # Si es un cliente -> solo ve sus tickets
    if current_user.role == UserRole.customer or current_user.role.value == "customer":
        # print(f"Customer {current_user.id} solo ve sus tickets")
        base_query = base_query.where(Ticket.customer_id == current_user.id)

    elif customer_id:
        # print(f"Agent filtrando por customer_id: {customer_id}")
        # si es un agente -> puede filtrar por customer_id
        base_query = base_query.where(Ticket.customer_id == customer_id)

    # total sin filtros
    total_tickets = db.scalar(
        select(func.count()).select_from(
            base_query.subquery()
        )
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
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Obtener un ticket por su id
    """
    base_query = select(Ticket).where(Ticket.id == ticket_id)

    # Si es un cliente -> solo ve sus propios tickets
    if current_user.role == "customer":
        base_query = base_query.where(Ticket.customer_id == current_user.id)

    ticket = db.scalar(base_query)

    if not ticket:
        raise HTTPException(404, "Ticket not found")

    return ticket


@router.put("/{ticket_id}/assign", response_model=TicketRead)
def assign_agent(
    ticket_id: int,
    agent_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_agent)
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
    db: Session = Depends(get_db),
    current_user: User = Depends(require_customer)
):
    """
    Marcar un ticket como resuelto
    """

    ticket = db.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(404, "Ticket not found")

    # solo el creador del ticket puede marcarlo como resuelto
    ensure_ticket_owner(ticket, current_user)

    if not ticket.resolver_agent_id:
        raise HTTPException(400, "Ticket has no assigned agent")

    if ticket.status == TicketStatus.resolved:
        raise HTTPException(400, "Ticket already resolved")

    if ticket.status == TicketStatus.closed:
        raise HTTPException(400, "Ticket already closed")

    ticket.status = TicketStatus.resolved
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
    db: Session = Depends(get_db),
    current_user: User = Depends(require_customer)
):
    """
    Calificar un ticket resuelto
    """
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")


    # solo el creador del ticket puede calificar
    ensure_ticket_owner(ticket, current_user)

    if rating_data.score < 1 or rating_data.score > 5:
        raise HTTPException(400, "Score must be between 1 and 5")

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
    db: Session = Depends(get_db),
    current_user: User = Depends(require_agent)
):
    """
    Marcar un ticket resuelto como cerrado
    """

    ticket = db.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(404, "Ticket not found")

    # Solo el agente que resolvió el ticket puede cerrarlo
    ensure_assigned_agent(ticket, current_user)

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
