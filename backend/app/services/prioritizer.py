from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.repositories.anomaly_repo import AnomalyRepository
from app.repositories.reading_repo import ReadingRepository
from app.repositories.round_repo import RoundRepository


class Prioritizer:
    def __init__(self, db: Session):
        self.db = db
        self.anomaly_repo = AnomalyRepository(db)
        self.reading_repo = ReadingRepository(db)
        self.round_repo = RoundRepository(db)

    def get_prioritized_assets(self, round_id: str) -> list[dict]:
        round_ = self.round_repo.get_by_id(round_id)
        if round_ is None:
            return []

        assets = self.db.query(Asset).all()
        asset_scores = []
        for asset in assets:
            score = 0
            crit_map = {"low": 1, "medium": 2, "high": 3}
            score += crit_map.get(asset.criticality, 1) * 10

            anomaly_count = self.anomaly_repo.count_by_asset(asset.id)
            score += anomaly_count * 5

            recent = self.reading_repo.get_recent_by_asset(asset.id, "temperature", limit=5)
            if recent:
                trend = sum(1 for i in range(1, len(recent)) if recent[i].value and recent[i-1].value and recent[i].value > recent[i-1].value)
                score += trend * 2

            asset_scores.append({
                "asset": asset,
                "priority_score": score,
            })

        asset_scores.sort(key=lambda x: x["priority_score"], reverse=True)
        return asset_scores
