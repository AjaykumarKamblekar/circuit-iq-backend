"""AI Insights endpoints"""

from fastapi import APIRouter, HTTPException
from app.schemas.insight import InsightResponse, InsightRequest
from app.services.gpt_reasoning import generate_insight
from app.services.market_data import get_stock_detail
from app.services.circuits import calculate_circuit_proximity
from app.services.indicators import calculate_indicators
from app.services.news_pipeline import get_news_for_stock

router = APIRouter()


@router.post("/insights", response_model=InsightResponse)
async def create_insight(request: InsightRequest):
    """Generate AI-powered insight for a stock"""
    
    # Fetch stock data
    stock = await get_stock_detail(request.symbol)
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Calculate metrics
    circuit_data = calculate_circuit_proximity(
        current_price=stock["current_price"],
        previous_close=stock["previous_close"]
    )
    
    indicators = calculate_indicators(stock["historical_data"])
    
    # Get recent news
    news = await get_news_for_stock(request.symbol, limit=5)
    
    # Generate insight
    insight = await generate_insight(
        symbol=request.symbol,
        stock_data=stock,
        circuit_data=circuit_data,
        indicators=indicators,
        news=news,
    )
    
    return insight


@router.get("/insights/{symbol}", response_model=InsightResponse)
async def get_insight(symbol: str):
    """Get latest insight for a stock"""
    
    # Fetch stock data
    stock = await get_stock_detail(symbol)
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    # Calculate metrics
    circuit_data = calculate_circuit_proximity(
        current_price=stock["current_price"],
        previous_close=stock["previous_close"]
    )
    
    indicators = calculate_indicators(stock["historical_data"])
    
    # Get recent news
    news = await get_news_for_stock(symbol, limit=5)
    
    # Generate insight
    insight = await generate_insight(
        symbol=symbol,
        stock_data=stock,
        circuit_data=circuit_data,
        indicators=indicators,
        news=news,
    )
    
    return insight
