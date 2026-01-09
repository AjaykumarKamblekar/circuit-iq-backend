"""News pipeline - Real news using browser-use"""

from typing import List, Dict
from app.core.logging import get_logger
from app.core.config import settings

logger = get_logger(__name__)

# Try to import browser-use news fetcher
try:
    from app.services.browser_news_fetcher import (
        fetch_news_with_browser,
        BROWSER_USE_AVAILABLE
    )
except ImportError as e:
    logger.warning(f"Could not import browser_news_fetcher: {e}")
    BROWSER_USE_AVAILABLE = False


async def get_news_for_stock(symbol: str, limit: int = 10, company_name: str = None) -> List[Dict]:
    """
    Get news for a specific stock using browser-use for web scraping
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE")
        limit: Maximum number of articles
        company_name: Full company name (optional, helps with search)
    
    Returns:
        List of news articles
    """
    
    # Check if browser-use is enabled in settings
    if not getattr(settings, 'ENABLE_BROWSER_USE', False):
        logger.info(f"📰 Browser-use is disabled. Set ENABLE_BROWSER_USE=true in .env to enable.")
        return []
    
    # Use browser-use if available and OpenAI key is configured
    if BROWSER_USE_AVAILABLE and settings.OPENAI_API_KEY:
        logger.info(f"📰 Fetching news for {symbol} using browser-use...")
        
        # Use company name if provided, otherwise use symbol
        search_name = company_name or symbol
        
        try:
            news = await fetch_news_with_browser(
                symbol=symbol,
                company_name=search_name,
                limit=limit
            )
            
            if news:
                logger.info(f"✅ Fetched {len(news)} news articles for {symbol}")
                return news
            else:
                logger.warning(f"⚠️  No news found for {symbol}")
                return []
        except Exception as e:
            logger.error(f"❌ Error fetching news with browser-use: {e}")
            return []
    else:
        if not BROWSER_USE_AVAILABLE:
            logger.warning(f"browser-use not available - cannot fetch news")
        elif not settings.OPENAI_API_KEY:
            logger.warning(f"OpenAI API key not configured - cannot use browser-use")
        
        return []


async def get_latest_news(limit: int = 20) -> List[Dict]:
    """Get latest news across all stocks
    
    Note: This would require browsing general market news
    Returns empty for now.
    """
    logger.info("Latest news fetching not implemented")
    return []
