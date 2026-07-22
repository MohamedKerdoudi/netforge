from sqlalchemy import Column, String, Float, DateTime, Text
from app.database import Base


class Anomaly(Base):
    __tablename__ = "anomalies"

    id = Column(String(20), primary_key=True)
    reading_id = Column(String(20), nullable=False, index=True)
    asset_id = Column(String(20), nullable=False, index=True)
    round_id = Column(String(20), nullable=False)
    type = Column(String(50), nullable=False)
    value = Column(Float, nullable=True)
    severity = Column(String(10), nullable=False)
    rule = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, nullable=False)
