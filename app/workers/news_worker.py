"""Background worker for news ingestion"""

import asyncio
from datetime import datetime
from app.core.config import settings
from app.core.logging import get_logger
from app.services.news_pipeline import get_latest_news

logger = get_logger(__name__)


async def fetch_and_store_news():
    """Fetch and store news periodically"""
    
    logger.info("Starting news fetch")
    
    try:
        news_items = await get_latest_news(limit=50)
        logger.info(f"Fetched {len(news_items)} news items")
        
        # TODO: Store in database
        
    except Exception as e:
        logger.error(f"Error fetching news: {e}")


async def news_worker():
    """Background worker for continuous news ingestion"""
    
    logger.info("Starting news worker")
    
    while True:
        try:
            await fetch_and_store_news()
            await asyncio.sleep(settings.NEWS_FETCH_INTERVAL)
        except Exception as e:
            logger.error(f"News worker error: {e}")
            await asyncio.sleep(60)  # Wait before retrying


if __name__ == "__main__":
    asyncio.run(news_worker())
