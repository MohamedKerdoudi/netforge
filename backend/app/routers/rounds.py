from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import get_current_technician
from app.models.technician import Technician
from app.models.round import Round
from app.models.round_asset import round_assets
from app.schemas.round import RoundWithAssets
from app.repositories.round_repo import RoundRepository
from app.services.prioritizer import Prioritizer

router = APIRouter(prefix="/rounds", tags=["rounds"])


@router.get("", response_model=list[RoundWithAssets])
def list_rounds(
    db: Session = Depends(get_db),
    _: Technician = Depends(get_current_technician),
):
    repo = RoundRepository(db)
    rounds = repo.get_all()
    result = []
    for r in rounds:
        rows = db.execute(
            round_assets.select().where(round_assets.c.round_id == r.id)
        ).fetchall()
        asset_ids = [row.asset_id for row in rows]
        covered_ids = [row.asset_id for row in rows if row.covered]
        result.append(RoundWithAssets(
            id=r.id,
            date=r.date,
            technician_id=r.technician_id,
            technician_name=r.technician_name,
            status=r.status,
            load=r.load,
            duration_min=r.duration_min,
            asset_ids=asset_ids,
            covered_asset_ids=covered_ids,
        ))
    return result


@router.get("/{round_id}/prioritize")
def prioritize_round(
    round_id: str,
    db: Session = Depends(get_db),
    _: Technician = Depends(get_current_technician),
):
    prioritizer = Prioritizer(db)
    return prioritizer.get_prioritized_assets(round_id)
