from pydantic import BaseModel
from datetime import date
from typing import Optional


class RoundOut(BaseModel):
    id: str
    date: date
    technician_id: Optional[int] = None
    technician_name: str
    status: str
    load: float
    duration_min: Optional[float] = None

    model_config = {"from_attributes": True}


class RoundWithAssets(RoundOut):
    asset_ids: list[str] = []
    covered_asset_ids: list[str] = []
