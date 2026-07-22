from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AnomalyOut(BaseModel):
    id: str
    reading_id: str
    asset_id: str
    round_id: str
    type: str
    value: Optional[float] = None
    severity: str
    rule: str
    message: str
    timestamp: datetime

    model_config = {"from_attributes": True}
