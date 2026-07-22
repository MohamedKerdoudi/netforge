from sqlalchemy import Table, Column, String, Boolean
from app.database import Base

round_assets = Table(
    "round_assets",
    Base.metadata,
    Column("round_id", String(20), primary_key=True),
    Column("asset_id", String(20), primary_key=True),
    Column("covered", Boolean, default=False),
)
