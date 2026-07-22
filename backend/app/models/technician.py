from sqlalchemy import Column, Integer, String, Enum as SAEnum
from app.database import Base
import enum


class TechnicianRole(str, enum.Enum):
    technician = "technician"
    supervisor = "supervisor"
    admin = "admin"


class Technician(Base):
    __tablename__ = "technicians"

    id = Column(Integer, primary_key=True, index=True)
    matricule = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(TechnicianRole), default=TechnicianRole.technician, nullable=False)
