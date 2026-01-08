import enum
from sqlalchemy import Column, Integer, String, Enum
from app.database import Base


class CustomerSegment(enum.Enum):
    guerrero = "guerrero"
    espartano = "espartano"
    heroe = "heroe"
    rey = "rey"
    titan = "titan"
    dios = "dios"


class CustomerChannel(enum.Enum):
    email = "email"
    web = "web"
    whatsapp = "whatsapp"


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)

    segment = Column(
        Enum(CustomerSegment, name='customer_segment_enum'),
        nullable=False
    )

    channel = Column(
        Enum(CustomerChannel, name='customer_channel_enum'),
        nullable=False
    )
