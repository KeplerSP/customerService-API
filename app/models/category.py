from sqlalchemy import Column, Integer, String
from app.database import Base


class TicketCategory(Base):
    __tablename__ = "categories"    # dentro de SQL

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
