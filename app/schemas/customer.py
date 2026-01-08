from enum import Enum
from pydantic import BaseModel

class CustomerSegment(str, Enum):
    guerrero = "guerrero"
    espartano = "espartano"
    heroe = "heroe"
    rey = "rey"
    titan = "titan"
    dios = "dios"

class CustomerChannel(str, Enum):
    email = "email"
    web = "web"
    whatsapp = "whatsapp"


class CustomerChannel(str, Enum):
    email = "email"
    web = "web"
    whatsapp = "whatsapp"


class CustomerBase(BaseModel):
    name: str
    segment: CustomerSegment = CustomerSegment.guerrero
    channel: CustomerChannel


class CustomerCreate(CustomerBase):
    # Podemos extender sus atributos en un futuro
    pass


class CustomerRead(CustomerBase):
    # Podemos extender sus atributos en un futuro
    id: int

    class Config:
        from_attributes = True
