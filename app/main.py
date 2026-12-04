from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db

app = FastAPI(
    title="Smart CCTV AI",
    version="0.1.0",
    description="Backend API for the Smart CCTV AI platform.",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/health/database")
def health_database(db: Session = Depends(get_db)) -> dict:
    """Run a real query to verify PostgreSQL connectivity."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as exc:
        return {"status": "unhealthy", "error": type(exc).__name__}
