import hashlib , os ,jwt, uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.token import Token
from models.service import Service
from dotenv import load_dotenv
load_dotenv()
SECRET_KEY = os.environ["SECRET_KEY"]


class AuthService:

    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        return AuthService.hash_password(password) == password_hash

    @staticmethod
    def create_token(user_id: str, db: Session, expires_minutes: int = 60*24) -> str:
        # Générer JWT
        payload = {
            "user_id": user_id,
            "exp": datetime.utcnow() + timedelta(minutes=expires_minutes)
        }
        token_str = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

        # Stocker token en DB
        new_token = Token(
            user_id=user_id,
            token=token_str,
            expires_at=datetime.utcnow() + timedelta(minutes=expires_minutes)
        )
        db.add(new_token)
        db.commit()
        db.refresh(new_token)

        return token_str

    @staticmethod
    def decode_token(token: str) -> dict | None:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            return payload
        except Exception:
            return None