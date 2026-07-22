from datetime import datetime, timedelta, timezone
import bcrypt
from jose import jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.models.technician import Technician
from app.repositories.technician_repo import TechnicianRepository


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = TechnicianRepository(db)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())

    def hash_password(self, password: str) -> str:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    def authenticate(self, matricule: str, password: str) -> Technician | None:
        tech = self.repo.get_by_matricule(matricule)
        if tech is None:
            return None
        if not self.verify_password(password, tech.password_hash):
            return None
        return tech

    def create_token(self, tech: Technician) -> str:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expiration_minutes)
        payload = {
            "sub": tech.matricule,
            "name": tech.name,
            "role": tech.role,
            "exp": expire,
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
