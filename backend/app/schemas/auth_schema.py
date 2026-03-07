from pydantic import BaseModel, EmailStr, Field
from typing import Literal

# Schema pour login
class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="Email du service")
    password: str = Field(..., min_length=6, description="Mot de passe du service")

# Schema pour signup
class SignupRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Nom du service")
    email: EmailStr = Field(..., description="Email unique du service")
    password: str = Field(..., min_length=6, max_length=50, description="Mot de passe")
    category: Literal["bank", "hotel", "hospital", "pharmacie", "other"] = Field(
        ..., description="Catégorie du service"
    )

# Schema pour la réponse auth
class AuthResponse(BaseModel):
    access_token: str = Field(..., description="Token JWT")
    token_type: str = Field("bearer", description="Type de token, toujours bearer")