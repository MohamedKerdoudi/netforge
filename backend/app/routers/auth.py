from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    auth_service = AuthService(db)
    tech = auth_service.authenticate(req.matricule, req.password)
    if tech is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Matricule ou mot de passe invalide",
        )
    token = auth_service.create_token(tech)
    return TokenResponse(
        access_token=token,
        technician={
            "id": tech.id,
            "matricule": tech.matricule,
            "name": tech.name,
            "role": tech.role,
        },
    )
