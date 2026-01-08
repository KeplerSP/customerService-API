from datetime import datetime
from pydantic import BaseModel

class TicketRatingCreate(BaseModel):
    score: int
    comment: str | None = None


class TicketRatingRead(BaseModel):
    id: int                  # id del rating
    ticket_id: int           # id del ticket
    score: int
    comment: str | None
    created_at: datetime

    class Config:
        from_attributes = True
