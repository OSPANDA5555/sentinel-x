from fastapi import APIRouter
from app.core.database import check_db_connection

router = APIRouter()

@router.get("/health")
def health_check():
    """Health check endpoint required by SENTINEL-X spec."""
    db_ok = check_db_connection()
    return {
        "status": "ok",
        "service": "sentinel-x",
        "database": "connected" if db_ok else "disconnected"
    }
