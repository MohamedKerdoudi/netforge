from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.middleware.auth import get_current_technician
from app.models.technician import Technician
from app.models.reading import Reading
from app.schemas.reading import ReadingCreate, ReadingOut
from app.repositories.reading_repo import ReadingRepository
from app.services.anomaly_detector import AnomalyDetector

router = APIRouter(prefix="/readings", tags=["readings"])


@router.get("", response_model=list[ReadingOut])
def list_readings(
    asset_id: Optional[str] = Query(None),
    type: Optional[str] = Query(None),
    round_id: Optional[str] = Query(None),
    limit: int = Query(100),
    offset: int = Query(0),
    db: Session = Depends(get_db),
    _: Technician = Depends(get_current_technician),
):
    repo = ReadingRepository(db)
    return repo.get_all(asset_id=asset_id, type=type, round_id=round_id, limit=limit, offset=offset)


@router.post("", response_model=dict)
def create_reading(
    data: ReadingCreate,
    db: Session = Depends(get_db),
    _: Technician = Depends(get_current_technician),
):
    repo = ReadingRepository(db)
    detector = AnomalyDetector(db)

    reading = Reading(
        id=data.id or f"RD-{data.timestamp.strftime('%Y%m%d%H%M%S%f')}",
        asset_id=data.asset_id,
        round_id=data.round_id,
        type=data.type,
        value=data.value,
        value_text=data.value_text,
        unit=data.unit,
        timestamp=data.timestamp,
        load=data.load,
    )
    repo.create(reading)

    anomaly = detector.evaluate_reading(reading)
    if anomaly:
        db.add(anomaly)
        db.commit()
        return {"reading": ReadingOut.model_validate(reading), "anomaly": anomaly.message, "severity": anomaly.severity}

    drifts = detector.detect_drift(reading.asset_id, reading.type)
    for d in drifts:
        db.add(d)
    if drifts:
        db.commit()
        return {"reading": ReadingOut.model_validate(reading), "anomaly": drifts[0].message, "severity": drifts[0].severity}

    return {"reading": ReadingOut.model_validate(reading), "anomaly": None}
