import enum
from sqlalchemy import Column, Integer, String, Boolean, Enum
from app.database import Base


class Area(enum.Enum):
    ventas = "ventas"
    servicio_tecnico = "servicio_tecnico"
    reclamos = "reclamos"


class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    area = Column(
        Enum(Area, name='area'),
        nullable=True
    )
    level = Column(String(20), nullable=False)  # junior | mid | senior
    active = Column(Boolean, default=True)
