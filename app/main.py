"""FastAPI Application Entry Point"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.api.routes import health, stocks, news, insights, analyze, sync
from app.db.base import Base
from app.db.session import engine, async_session_factory
from app.services.stock_initializer import initialize_stocks

# Import models to register them with Base (must be after Base import)
from app.models import stock, news as news_model, insight  # noqa

# Setup logging
setup_logging()
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered Indian stock market intelligence system",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(stocks.router, prefix="/api/v1", tags=["stocks"])
app.include_router(news.router, prefix="/api/v1", tags=["news"])
app.include_router(insights.router, prefix="/api/v1", tags=["insights"])
app.include_router(analyze.router, prefix="/api/v1", tags=["analyze"])
app.include_router(sync.router, prefix="/api/v1", tags=["sync"])


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"NSE API enabled: {settings.NSE_API_ENABLED}")
    logger.info(f"Real market data: {settings.USE_REAL_MARKET_DATA}")
    
    # Create database tables
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
        
        # Initialize stocks in database
        async with async_session_factory() as db:
            await initialize_stocks(db)
            
    except Exception as e:
        logger.error(f"Error during startup: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info(f"Shutting down {settings.APP_NAME}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
