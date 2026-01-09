"""Health check endpoints"""

from fastapi import APIRouter
from datetime import datetime
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@router.get("/health/ready")
async def readiness_check():
    """Readiness check endpoint"""
    return {
        "status": "ready",
        "nse_api": "enabled" if settings.NSE_API_ENABLED else "disabled",
        "redis": "enabled" if settings.USE_REDIS else "disabled",
        "real_data": "enabled" if settings.USE_REAL_MARKET_DATA else "disabled",
    }
