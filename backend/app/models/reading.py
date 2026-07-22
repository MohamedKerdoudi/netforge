from sqlalchemy import Column, String, Float, DateTime
from app.database import Base


class Reading(Base):
    __tablename__ = "readings"

    id = Column(String(20), primary_key=True)
    asset_id = Column(String(20), nullable=False, index=True)
    round_id = Column(String(20), nullable=False, index=True)
    type = Column(String(50), nullable=False)
    value = Column(Float, nullable=True)
    value_text = Column(String(50), nullable=True)
    unit = Column(String(10), nullable=True)
    timestamp = Column(DateTime, nullable=False)
    load = Column(Float, nullable=True)
    is_error = Column(String(10), nullable=True)
