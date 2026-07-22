from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.middleware.auth import get_current_technician
from app.models.technician import Technician
from app.schemas.anomaly import AnomalyOut
from app.repositories.anomaly_repo import AnomalyRepository

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


@router.get("", response_model=list[AnomalyOut])
def list_anomalies(
    severity: Optional[str] = Query(None),
    asset_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    _: Technician = Depends(get_current_technician),
):
    repo = AnomalyRepository(db)
    return repo.get_all(severity=severity, asset_id=asset_id)
