from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.logging import get_logger, setup_logging
from app.modules.zones.router import router as zones_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.clients.router import router as clients_router
from app.modules.colis.router import router as colis_router
from app.modules.chatbot.router import router as chatbot_router
setup_logging()

logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="API REST de gestion logistique SmartLogi (SDMS).",
)
app.include_router(zones_router, prefix="/api/v1")
app.include_router(livreurs_router, prefix="/api/v1")
app.include_router(clients_router, prefix="/api/v1")
app.include_router(colis_router, prefix="/api/v1")
app.include_router(chatbot_router, prefix="/api/v1")
@app.get("/health", tags=["health"])
def health_check(db: Session = Depends(get_db) )-> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}