from sqlalchemy import Column, String, Float, JSON
from app.database import Base


class Asset(Base):
    __tablename__ = "assets"

    id = Column(String(20), primary_key=True)
    tag = Column(String(20), nullable=False)
    type = Column(String(50), nullable=False)
    location = Column(String(200), nullable=False)
    criticality = Column(String(10), nullable=False)
    thresholds = Column(JSON, nullable=False)
