from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ReadingCreate(BaseModel):
    id: Optional[str] = None
    asset_id: str
    round_id: str
    type: str
    value: Optional[float] = None
    value_text: Optional[str] = None
    unit: Optional[str] = None
    timestamp: datetime
    load: Optional[float] = None


class ReadingOut(BaseModel):
    id: str
    asset_id: str
    round_id: str
    type: str
    value: Optional[float] = None
    value_text: Optional[str] = None
    unit: Optional[str] = None
    timestamp: datetime
    load: Optional[float] = None
    is_error: Optional[str] = None

    model_config = {"from_attributes": True}
