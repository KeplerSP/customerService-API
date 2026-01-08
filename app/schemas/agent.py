from enum import Enum
from pydantic import BaseModel


class Area(str, Enum):
    ventas = "ventas"
    servicio_tecnico = "servicio_tecnico"
    reclamos = "reclamos"


class AgentBase(BaseModel):
    name: str
    area: Area | None = None
    level: str
    active: bool = True


class AgentCreate(AgentBase):
    pass


class AgentRead(AgentBase):
    id: int

    class Config:
        from_attributes = True
