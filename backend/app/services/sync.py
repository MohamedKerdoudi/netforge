from datetime import datetime
from sqlalchemy.orm import Session

from app.models.reading import Reading
from app.repositories.reading_repo import ReadingRepository
from app.services.anomaly_detector import AnomalyDetector


class SyncService:
    def __init__(self, db: Session):
        self.db = db
        self.reading_repo = ReadingRepository(db)
        self.detector = AnomalyDetector(db)

    def sync_readings(self, readings_data: list[dict]) -> dict:
        imported = 0
        skipped = 0
        errors = []
        new_anomalies = []

        for rd in readings_data:
            try:
                if "id" not in rd or not rd["id"]:
                    rd["id"] = f"RD-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"

                if self.reading_repo.exists(rd["id"]):
                    skipped += 1
                    continue

                if rd.get("value") is None and rd.get("value_text") is None:
                    errors.append(f"Reading {rd['id']}: no value provided")
                    skipped += 1
                    continue

                reading = Reading(**rd)
                self.reading_repo.create(reading)

                anomaly = self.detector.evaluate_reading(reading)
                if anomaly:
                    self.db.add(anomaly)
                    self.db.commit()
                    new_anomalies.append(anomaly)

                imported += 1
            except Exception as e:
                errors.append(f"Error importing {rd.get('id', 'unknown')}: {str(e)}")
                skipped += 1

        return {
            "imported": imported,
            "skipped": skipped,
            "errors": errors,
            "anomalies_detected": len(new_anomalies),
        }
