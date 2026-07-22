from sqlalchemy.orm import Session
from app.models.anomaly import Anomaly
from typing import Optional


class AnomalyRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, severity: Optional[str] = None,
                asset_id: Optional[str] = None) -> list[Anomaly]:
        q = self.db.query(Anomaly)
        if severity:
            q = q.filter(Anomaly.severity == severity)
        if asset_id:
            q = q.filter(Anomaly.asset_id == asset_id)
        return q.order_by(Anomaly.timestamp.desc()).all()

    def create(self, anomaly: Anomaly) -> Anomaly:
        self.db.add(anomaly)
        self.db.commit()
        self.db.refresh(anomaly)
        return anomaly

    def count_by_asset(self, asset_id: str) -> int:
        return self.db.query(Anomaly).filter(Anomaly.asset_id == asset_id).count()
