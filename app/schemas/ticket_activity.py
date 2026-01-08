from datetime import datetime
from pydantic import BaseModel

class TicketActivityBase(BaseModel):
    ticket_id: int
    agent_id: int
    action_type: str


class TicketActivityCreate(TicketActivityBase):
    pass


class TicketActivityRead(TicketActivityBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
