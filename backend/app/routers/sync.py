from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import get_current_technician
from app.models.technician import Technician
from app.schemas.sync import SyncRequest, SyncResult
from app.services.sync import SyncService

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("", response_model=SyncResult)
def sync_readings(
    data: SyncRequest,
    db: Session = Depends(get_db),
    _: Technician = Depends(get_current_technician),
):
    service = SyncService(db)
    result = service.sync_readings([r.model_dump() for r in data.readings])
    return SyncResult(**result)
