from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models.service import Service
from services.auth_service import AuthService
from schemas.auth_schema import LoginRequest, SignupRequest, AuthResponse

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- LOGIN ----------------
@router.post("/login", response_model=AuthResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user: Service | None = db.query(Service).filter(Service.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Service non trouvé")

    if not AuthService.verify_password(data.password, user.password_hash):#type:ignore
        raise HTTPException(status_code=400, detail="Mot de passe incorrect")

    token = AuthService.create_token(user.id, db)#type:ignore
    return AuthResponse(access_token=token, token_type="bearer")

# ---------------- SIGNUP ----------------
@router.post("/signup", response_model=AuthResponse)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    if db.query(Service).filter(Service.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email déjà utilisé")

    password_hash = AuthService.hash_password(data.password)
    new_service = Service(
        name=data.name,
        email=data.email,
        password_hash=password_hash,
        category=data.category
    )
    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    token = AuthService.create_token(new_service.id, db)#type:ignore
    return AuthResponse(access_token=token, token_type="bearer")

# ---------------- LOGOUT ----------------
@router.post("/logout")
def logout():
    return {"detail": "Logout effectué côté client"}