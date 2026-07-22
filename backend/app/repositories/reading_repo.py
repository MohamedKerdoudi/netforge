from sqlalchemy.orm import Session
from app.models.reading import Reading
from typing import Optional


class ReadingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, asset_id: Optional[str] = None, type: Optional[str] = None,
                round_id: Optional[str] = None, limit: int = 100, offset: int = 0) -> list[Reading]:
        q = self.db.query(Reading)
        if asset_id:
            q = q.filter(Reading.asset_id == asset_id)
        if type:
            q = q.filter(Reading.type == type)
        if round_id:
            q = q.filter(Reading.round_id == round_id)
        return q.order_by(Reading.timestamp.desc()).offset(offset).limit(limit).all()

    def get_by_id(self, reading_id: str) -> Reading | None:
        return self.db.query(Reading).filter(Reading.id == reading_id).first()

    def get_recent_by_asset(self, asset_id: str, type: str, limit: int = 10) -> list[Reading]:
        return (
            self.db.query(Reading)
            .filter(Reading.asset_id == asset_id, Reading.type == type)
            .order_by(Reading.timestamp.desc())
            .limit(limit)
            .all()
        )

    def create(self, reading: Reading) -> Reading:
        self.db.add(reading)
        self.db.commit()
        self.db.refresh(reading)
        return reading

    def exists(self, reading_id: str) -> bool:
        return self.db.query(Reading).filter(Reading.id == reading_id).first() is not None
