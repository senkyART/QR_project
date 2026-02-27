from pydantic import BaseModel
from datetime import datetime

# ce qu'on reçoit du client pour créer un ticket
class TicketCreateSchema(BaseModel):
    service_id: str
    client_name: str

# ce qu'on renvoie au client après création
class TicketResponseSchema(BaseModel):
    ticket_id: int
    service_id: str
    client_name: str
    created_at: datetime
    message: str

    class Config:
        orm_mode = True