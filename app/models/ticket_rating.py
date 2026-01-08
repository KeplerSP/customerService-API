from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)
from sqlalchemy.sql import func
from app.database import Base

class TicketRating(Base):
    __tablename__ = "ticket_ratings"

    id = Column(Integer, primary_key=True, index=True)  # del rating
    
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False, unique=True)
    
    score = Column(Integer, nullable=False)  # 1 - 5
    comment = Column(String(300), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
