from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func


class Ticket(Base):
    __tablename__ = "tickets"   # dentro de SQL

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    priority = Column(String(50), default="medium")  # low | medium | high
    status = Column(String(50), default="open")  # open | in_progress | resolved | closed

    created_at = Column(
        DateTime, 
        server_default=text('CURRENT_TIMESTAMP'),  # MySQL entiende esto mejor
        nullable=False
    )
    resolved_at = Column(DateTime, nullable=True)

    # Definimos claves foráneas
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    resolver_agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)

    # Las relaciones permiten movernos de un modelo a otro
    # Similar a acceder a un struct dentro de otro struct
    category = relationship("TicketCategory")
    created_by = relationship("Customer", foreign_keys=[customer_id])
    resolved_by = relationship("Agent", foreign_keys=[resolver_agent_id])

    # * NOTA:
    # relationship lee el nombre de la CLASE del modelo SQLAlchemy, registrada en el mapper registry de Base
