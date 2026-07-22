from sqlalchemy.orm import Session
from app.models.round import Round


class RoundRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[Round]:
        return self.db.query(Round).order_by(Round.date.desc()).all()

    def get_by_id(self, round_id: str) -> Round | None:
        return self.db.query(Round).filter(Round.id == round_id).first()

    def create(self, round_: Round) -> Round:
        self.db.add(round_)
        self.db.commit()
        self.db.refresh(round_)
        return round_
