from pydantic import BaseModel


class AssetOut(BaseModel):
    id: str
    tag: str
    type: str
    location: str
    criticality: str
    thresholds: dict

    model_config = {"from_attributes": True}
