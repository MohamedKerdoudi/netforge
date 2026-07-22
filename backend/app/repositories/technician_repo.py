from sqlalchemy.orm import Session
from app.models.technician import Technician


class TechnicianRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_matricule(self, matricule: str) -> Technician | None:
        return self.db.query(Technician).filter(Technician.matricule == matricule).first()

    def create(self, matricule: str, name: str, password_hash: str, role: str = "technician") -> Technician:
        tech = Technician(
            matricule=matricule,
            name=name,
            password_hash=password_hash,
            role=role,
        )
        self.db.add(tech)
        self.db.commit()
        self.db.refresh(tech)
        return tech
