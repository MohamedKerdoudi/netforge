from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import get_current_technician
from app.models.technician import Technician
from app.schemas.asset import AssetOut
from app.repositories.asset_repo import AssetRepository

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("", response_model=list[AssetOut])
def list_assets(
    db: Session = Depends(get_db),
    _: Technician = Depends(get_current_technician),
):
    repo = AssetRepository(db)
    return repo.get_all()
