from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

# Database Conexion
from app.deps import get_db

# Models
from app.models.agent import Agent
from app.models.ticket import Ticket

# Schemas
from app.schemas.agent import AgentCreate, AgentRead

router = APIRouter()


@router.post("/", response_model=AgentRead, status_code=status.HTTP_201_CREATED)
def create_agent(agent_data: AgentCreate, db: Session = Depends(get_db)):
    """
    Crear un nuevo agente.
    """

    if not agent_data.name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Agent name cannot be empty"
        )

    # 2. Verificar nombre duplicado
    existing_agent = db.execute(
        select(Agent).where(Agent.name == agent_data.name)
    ).scalars().first()

    if existing_agent:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An agent with this name already exists"
        )

    agent = Agent(
        name=agent_data.name,
        area=agent_data.area,
        level=agent_data.level,
        active=agent_data.active
    )

    db.add(agent)   # iniciar commit
    db.commit()     # confirmar commit
    db.refresh(agent)   # refrescar tablas

    return agent


@router.get("/", response_model=list[AgentRead])
def list_agents(db: Session = Depends(get_db)):
    """
    Listar a todos los agentes.
    """
    query = select(Agent).order_by(Agent.name)
    agents = db.scalars(query).all()
    return agents


@router.get("/{agent_id}", response_model=AgentRead)
def get_agent(agent_id: int, db: Session = Depends(get_db)):
    """
    Obter un agente por su ID.
    """
    agent = db.get(Agent, agent_id)

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )

    return agent
