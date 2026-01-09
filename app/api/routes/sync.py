"""Stock synchronization endpoints"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.nse_sync import sync_nse_securities, get_stock_count
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/sync-stocks")
async def sync_stocks_from_nse(db: AsyncSession = Depends(get_db)):
    """
    Sync all securities from NSE to database
    
    - Fetches complete list from NSE India
    - Adds new stocks to database
    - Updates existing stock names if changed
    - Returns sync statistics
    
    This endpoint:
    - Fetches ~2000+ stocks from NSE
    - Only includes EQ (equity) series
    - Takes 5-10 seconds to complete
    """
    try:
        logger.info("API: Sync stocks from NSE requested")
        
        # Get current count
        count_before = await get_stock_count(db)
        
        # Perform sync
        result = await sync_nse_securities(db)
        
        # Get new count
        count_after = await get_stock_count(db)
        
        return {
            "success": result['success'],
            "message": result['message'],
            "stats": {
                **result['stats'],
                "count_before": count_before,
                "count_after": count_after,
            }
        }
        
    except Exception as e:
        logger.error(f"Error in sync endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to sync stocks: {str(e)}"
        )


@router.get("/stocks/count")
async def get_stocks_count(db: AsyncSession = Depends(get_db)):
    """Get total count of stocks in database"""
    try:
        count = await get_stock_count(db)
        return {
            "total_stocks": count,
            "message": f"Database contains {count} stocks"
        }
    except Exception as e:
        logger.error(f"Error getting stock count: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stock count: {str(e)}"
        )
