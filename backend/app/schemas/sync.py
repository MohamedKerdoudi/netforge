from pydantic import BaseModel
from app.schemas.reading import ReadingCreate


class SyncRequest(BaseModel):
    readings: list[ReadingCreate]


class SyncResult(BaseModel):
    imported: int
    skipped: int
    errors: list[str]
