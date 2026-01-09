"""News endpoints - Real news only"""

from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional
from app.schemas.news import NewsResponse
from app.services.news_pipeline import get_news_for_stock, get_latest_news

router = APIRouter()


@router.get("/news", response_model=List[NewsResponse])
async def list_news(
    limit: int = Query(20, ge=1, le=100),
    symbol: Optional[str] = None,
    sentiment: Optional[str] = None,
):
    """Get latest news with optional filters
    
    Note: News integration not yet implemented. Returns empty list.
    """
    if symbol:
        news_items = await get_news_for_stock(symbol, limit=limit)
    else:
        news_items = await get_latest_news(limit=limit)
    
    if sentiment:
        news_items = [n for n in news_items if n.get("sentiment") == sentiment]
    
    return news_items


@router.get("/news/{news_id}", response_model=NewsResponse)
async def get_news_item(news_id: str):
    """Get specific news item
    
    Note: News integration not yet implemented.
    """
    raise HTTPException(status_code=404, detail="News item not found")
