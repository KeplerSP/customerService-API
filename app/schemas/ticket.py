from enum import Enum
from pydantic import BaseModel
from datetime import datetime


class TicketStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"


class TicketPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TicketBase(BaseModel):
    #  Define los atributos en cómun de todo ticket
    title: str
    description: str
    priority: TicketPriority = TicketPriority.medium
    status: TicketStatus = TicketStatus.open
    category_id: int
    customer_id: int    # creador del ticket


class TicketCreate(TicketBase):
    """
    Schema para crear un ticket
    """
    pass


# class TicketUpdate(BaseModel):
#     """
#     Schema para actualizar un ticket
#     """
#     status: TicketStatus | None = None
#     priority: TicketPriority | None = None
#     resolver_agent_id: int | None = None
#     resolved_at: datetime | None = None


class TicketRead(TicketBase):
    #  Podemos extender sus atributos en un futuro
    """
    Schema para leer un ticket
    """
    id: int
    created_at: datetime
    resolved_at: datetime | None = None
    resolver_agent_id: int | None = None

    class Config:
        from_attributes = True


# * RESPONSE DE TODOS LOS TICKETS

class TicketListMeta(BaseModel):
    total_tickets: int
    returned_tickets: int


class TicketListFilters(BaseModel):
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    category_id: int | None = None
    customer_id: int | None = None
    agent_id: int | None = None


class TicketListResponse(BaseModel):
    meta: TicketListMeta
    filters: TicketListFilters
    data: list[TicketRead]
