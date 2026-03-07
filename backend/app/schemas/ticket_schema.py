from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

# ===== REQUEST SCHEMAS =====

class OnlineTicketRequest(BaseModel):
    service_id: str = Field(..., description="UUID of the service")
    client_id: str = Field(..., description="Unique identifier for the client")
    client_name: str = Field(default="Client", description="Client's name")

class ManualTicketRequest(BaseModel):
    service_id: str = Field(..., description="UUID of the service")
    client_name: str = Field(..., min_length=1, max_length=100, description="Client's name")

class CallNextTicketRequest(BaseModel):
    service_id: str = Field(..., description="UUID of the service")
    counter_id: int = Field(..., description="ID of the counter calling the ticket")

# ===== RESPONSE SCHEMAS =====

class TicketResponseSchema(BaseModel):
    ticket_id: int
    ticket_number: int
    service_id: str
    client_name: str
    source: str
    status: str
    position_in_queue: Optional[int] = None
    estimated_wait_minutes: Optional[float] = None
    created_at: datetime
    message: str

    class Config:
        orm_mode = True

class CallNextResponseSchema(BaseModel):
    message: str
    ticket_id: int
    ticket_number: int
    client_name: str
    counter_id: int
    called_at: datetime

class EstimationResponseSchema(BaseModel):
    ticket_id: int
    position_in_queue: int
    estimated_wait_minutes: float
    average_service_time: float

    class Config:
        orm_mode = True