from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.logging import get_logger, setup_logging

setup_logging()

logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="API REST de gestion logistique SmartLogi (SDMS).",
)

@app.get("/health", tags=["health"])
def health_check(db: Session = Depends(get_db) )-> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}