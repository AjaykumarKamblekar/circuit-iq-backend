"""Configuration management"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # App
    APP_NAME: str = "CircuitIQ"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database (SQLite for simplicity)
    DATABASE_URL: str = "sqlite+aiosqlite:///./circuitiq.db"
    
    # Redis
    REDIS_URL: Optional[str] = None
    USE_REDIS: bool = False
    
    # OpenAI (optional for enhanced insights)
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"  # Cost-effective model
    
    # Browser-use settings
    BROWSER_HEADLESS: bool = True  # Run browser in background by default (faster)
    ENABLE_BROWSER_USE: bool = False  # Disable browser-use by default (requires high OpenAI tier)
    
    # Market Data
    USE_REAL_MARKET_DATA: bool = True  # Enable real NSE API data
    NSE_API_ENABLED: bool = True  # Using official NSE internal endpoints
    NEWS_FETCH_INTERVAL: int = 300  # seconds
    MARKET_DATA_CACHE_TTL: int = 300  # Cache real data for 5 minutes (NSE updates slowly)
    
    # Circuit Limits
    CIRCUIT_LIMITS: list[float] = [5.0, 10.0, 20.0]
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
