import statistics
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.reading import Reading
from app.models.asset import Asset
from app.models.anomaly import Anomaly
from app.repositories.reading_repo import ReadingRepository
from app.repositories.anomaly_repo import AnomalyRepository
from app.repositories.asset_repo import AssetRepository


class AnomalyDetector:
    def __init__(self, db: Session):
        self.db = db
        self.reading_repo = ReadingRepository(db)
        self.anomaly_repo = AnomalyRepository(db)
        self.asset_repo = AssetRepository(db)
        self._counter = 0

    def _next_anomaly_id(self) -> str:
        self._counter += 1
        return f"AN-{self._counter:03d}"

    def evaluate_reading(self, reading: Reading) -> Anomaly | None:
        asset = self.asset_repo.get_by_id(reading.asset_id)
        if asset is None:
            return None
        thresholds = asset.thresholds
        if reading.type not in thresholds:
            return None

        threshold = thresholds[reading.type]

        if reading.type == "visual":
            expected = threshold.get("expected", "ok")
            text_val = (reading.value_text or "").strip().lower()
            if text_val and text_val != expected:
                return self._create_anomaly(
                    reading=reading,
                    severity="block",
                    rule=f"visual != {expected}",
                    message=f"Inspection visuelle: '{text_val}' != attendu '{expected}'",
                )
            return None

        if reading.value is None:
            return None

        max_val = threshold.get("max")
        min_val = threshold.get("min")
        load = reading.load or 50.0
        criticality_weight = {"low": 1.0, "medium": 1.5, "high": 2.0}.get(asset.criticality, 1.0)
        adjusted_threshold = max_val
        if max_val is not None:
            adjusted_threshold = max_val * (1.0 - (load / 100.0) * 0.1 * criticality_weight)
            if adjusted_threshold < max_val * 0.8:
                adjusted_threshold = max_val * 0.8

        if max_val is not None and reading.value > max_val:
            return self._create_anomaly(
                reading=reading,
                severity="block",
                rule=f"{reading.type} > seuil brut ({max_val})",
                message=f"{reading.type.capitalize()} {reading.value}{reading.unit or ''} > seuil {max_val}{reading.unit or ''}",
            )

        if max_val is not None and reading.value > adjusted_threshold:
            return self._create_anomaly(
                reading=reading,
                severity="warn",
                rule=f"{reading.type} > seuil ajusté charge ({adjusted_threshold:.1f})",
                message=f"{reading.type.capitalize()} {reading.value}{reading.unit or ''} > seuil ajusté {adjusted_threshold:.1f}{reading.unit or ''} (charge {load}%)",
            )

        if min_val is not None and reading.value < min_val:
            return self._create_anomaly(
                reading=reading,
                severity="warn",
                rule=f"{reading.type} < seuil min ({min_val})",
                message=f"{reading.type.capitalize()} {reading.value}{reading.unit or ''} < seuil min {min_val}{reading.unit or ''}",
            )

        return None

    def detect_drift(self, asset_id: str, measurement_type: str) -> list[Anomaly]:
        recent = self.reading_repo.get_recent_by_asset(asset_id, measurement_type, limit=20)
        if len(recent) < 5:
            return []

        values = [r.value for r in recent if r.value is not None]
        if len(values) < 5:
            return []

        recent_values = values[:5]
        older_values = values[5:]

        if len(older_values) < 3:
            return []

        recent_avg = statistics.mean(recent_values)
        older_avg = statistics.mean(older_values)

        drift_pct = ((recent_avg - older_avg) / older_avg) * 100 if older_avg != 0 else 0

        anomalies = []
        if drift_pct > 15:
            threshold_info = self._get_threshold(asset_id, measurement_type)
            anomalies.append(self._create_anomaly(
                reading=recent[0],
                severity="warn" if drift_pct < 25 else "block",
                rule=f"dérive lente {measurement_type} ({drift_pct:+.1f}%)",
                message=f"Dérive détectée sur {asset_id} {measurement_type}: moyenne récente {recent_avg:.1f} vs historique {older_avg:.1f} ({drift_pct:+.1f}%)",
            ))

        return anomalies

    def _get_threshold(self, asset_id: str, measurement_type: str) -> dict:
        asset = self.asset_repo.get_by_id(asset_id)
        if asset and measurement_type in asset.thresholds:
            return asset.thresholds[measurement_type]
        return {}

    def _create_anomaly(self, reading: Reading, severity: str, rule: str, message: str) -> Anomaly:
        return Anomaly(
            id=self._next_anomaly_id(),
            reading_id=reading.id,
            asset_id=reading.asset_id,
            round_id=reading.round_id,
            type=reading.type,
            value=reading.value,
            severity=severity,
            rule=rule,
            message=message,
            timestamp=reading.timestamp,
        )
