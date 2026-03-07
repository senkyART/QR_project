from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models.service import Service
from services.auth_service import AuthService
from schemas.auth_schema import LoginRequest, SignupRequest, AuthResponse

auth_router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

# ---------------- LOGIN ----------------
@auth_router.post("/login", response_model=AuthResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    normalized_email = data.email.strip().lower()
    user: Service | None = db.query(Service).filter(func.lower(Service.email) == normalized_email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Service non trouvé")

    if not AuthService.verify_password(data.password, user.password_hash):#type:ignore
        raise HTTPException(status_code=400, detail="Mot de passe incorrect")

    token = AuthService.create_token(user.id, db)#type:ignore
    return AuthResponse(access_token=token, token_type="bearer")

# ---------------- SIGNUP ----------------
@auth_router.post("/signup", response_model=AuthResponse)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    normalized_email = data.email.strip().lower()
    if db.query(Service).filter(func.lower(Service.email) == normalized_email).first():
        raise HTTPException(status_code=400, detail="Email déjà utilisé")

    password_hash = AuthService.hash_password(data.password)
    new_service = Service(
        name=data.name,
        email=normalized_email,
        password_hash=password_hash,
        category=data.category
    )
    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    token = AuthService.create_token(new_service.id, db)#type:ignore
    return AuthResponse(access_token=token, token_type="bearer")

# ---------------- LOGOUT ----------------
@auth_router.post("/logout")
def logout():
    return {"detail": "Logout effectué côté client"}