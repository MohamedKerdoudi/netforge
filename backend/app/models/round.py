from sqlalchemy import Column, String, Integer, Float, Date, Enum as SAEnum
from app.database import Base
import enum


class RoundStatus(str, enum.Enum):
    completed = "completed"
    partial = "partial"
    skipped = "skipped"


class Round(Base):
    __tablename__ = "rounds"

    id = Column(String(20), primary_key=True)
    date = Column(Date, nullable=False)
    technician_id = Column(Integer, nullable=True)
    technician_name = Column(String(100), nullable=False)
    status = Column(SAEnum(RoundStatus), nullable=False)
    load = Column(Float, nullable=False)
    duration_min = Column(Float, nullable=True)
