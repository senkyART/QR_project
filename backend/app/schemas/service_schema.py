# service_schema.py
from pydantic import BaseModel

# schema pour renvoyer les infos d'un service
class ServiceSchema(BaseModel):
    id: str  # UUID
    name: str
    category: str  # bank, hotel, hospital, pharmacie, other

    class Config:
        orm_mode = True