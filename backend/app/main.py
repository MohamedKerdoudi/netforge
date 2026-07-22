from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, assets, rounds, readings, anomalies, sync

app = FastAPI(title="HackHire API - Inspection Rounds", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(assets.router)
app.include_router(rounds.router)
app.include_router(readings.router)
app.include_router(anomalies.router)
app.include_router(sync.router)


@app.get("/health")
def health():
    return {"status": "ok"}
