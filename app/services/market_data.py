"""Market data service using NSE API - No mock data"""

from typing import List, Dict, Optional
from app.core.config import settings
from app.core.logging import get_logger
from app.services.cache_manager import cache

logger = get_logger(__name__)

# Import NSE API client
try:
    from app.services.nse_api_client import (
        fetch_stock_from_nse,
        fetch_multiple_stocks_from_nse,
        NSE_SYMBOLS,
    )
    NSE_API_AVAILABLE = True
    logger.info("NSE API client available")
except ImportError as e:
    logger.error(f"NSE API client not available: {e}")
    NSE_API_AVAILABLE = False


async def get_all_stocks(limit: int = 50, offset: int = 0) -> List[Dict]:
    """Get all stocks with current prices from NSE API only"""
    
    if not NSE_API_AVAILABLE:
        logger.error("NSE API client not available")
        return []
    
    try:
        # Check cache first
        cache_key = "all_stocks_nse"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            logger.info(f"Returning cached NSE stock data ({len(cached_data)} stocks)")
            return cached_data[offset:offset + limit]
        
        logger.info("Fetching real market data from NSE API")
        
        # Fetch from NSE with rate limiting (0.5s delay = 2 req/sec)
        stocks = await fetch_multiple_stocks_from_nse(NSE_SYMBOLS, delay=0.5)
        
        if stocks:
            logger.info(f"Successfully fetched {len(stocks)} stocks from NSE")
            # Cache for configured TTL
            cache.set(cache_key, stocks, ttl_seconds=settings.MARKET_DATA_CACHE_TTL)
            return stocks[offset:offset + limit]
        else:
            logger.warning("No NSE data received")
            return []
            
    except Exception as e:
        logger.error(f"Error fetching NSE data: {e}")
        return []


async def get_stock_detail(symbol: str) -> Optional[Dict]:
    """Get detailed stock information from NSE API only"""
    
    logger.info(f"")
    logger.info(f"📊 MARKET_DATA SERVICE: get_stock_detail('{symbol}')")
    
    if not NSE_API_AVAILABLE:
        logger.error("❌ NSE API client not available")
        return None
    
    try:
        # Check cache first
        cache_key = f"stock_detail_nse_{symbol}"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            logger.info(f"💾 CACHE HIT: Returning cached NSE data for {symbol}")
            logger.info(f"   Cache TTL: {settings.MARKET_DATA_CACHE_TTL}s")
            logger.info(f"   Price: ₹{cached_data.get('current_price', 'N/A')}")
            return cached_data
        
        logger.info(f"💾 CACHE MISS: No cached data for {symbol}")
        logger.info(f"🌐 Fetching real NSE data for {symbol}...")
        
        # Fetch from NSE API
        stock_data = await fetch_stock_from_nse(symbol)
        
        if stock_data:
            logger.info(f"✅ Successfully fetched NSE data for {symbol}")
            
            # Cache for configured TTL
            cache.set(cache_key, stock_data, ttl_seconds=settings.MARKET_DATA_CACHE_TTL)
            logger.info(f"💾 CACHED: Stored data with {settings.MARKET_DATA_CACHE_TTL}s TTL")
            
            return stock_data
        else:
            logger.warning(f"⚠️  No NSE data available for {symbol}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Error fetching NSE data for {symbol}: {e}")
        return None
