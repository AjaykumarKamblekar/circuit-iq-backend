"""Stock endpoints - Database + NSE data"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, func
from typing import List, Optional
from app.models.stock import Stock
from app.schemas.stock import StockResponse, StockDetailResponse
from app.services.market_data import get_stock_detail
from app.services.stock_initializer import get_all_stocks_from_db, update_stock_in_db
from app.services.circuits import calculate_circuit_proximity
from app.services.indicators import calculate_indicators
from app.db.session import get_db
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/stocks")
async def list_stocks(
    page: int = Query(1, ge=1, description="Page number (starts from 1)"),
    page_size: int = Query(50, ge=1, le=200, description="Items per page"),
    with_prices: bool = Query(False, description="Only stocks with price data"),
    search: Optional[str] = Query(None, description="Search by symbol or name"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated list of stocks from database
    
    - page: Page number (starts from 1)
    - page_size: Items per page (default: 50, max: 200)
    - with_prices: Only return stocks with price data
    - search: Search across ALL stocks by symbol or name
    
    Returns paginated response with metadata
    """
    
    # Calculate offset from page
    offset = (page - 1) * page_size
    
    # Build query
    query = select(Stock)
    
    # Apply search filter if provided (searches ALL stocks)
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                Stock.symbol.ilike(search_pattern),
                Stock.name.ilike(search_pattern)
            )
        )
    
    # Apply price filter if requested
    if with_prices:
        query = query.where(Stock.current_price > 0, Stock.previous_close > 0)
    
    # Get total count for pagination metadata
    count_query = select(func.count()).select_from(Stock)
    if search:
        search_pattern = f"%{search}%"
        count_query = count_query.where(
            or_(
                Stock.symbol.ilike(search_pattern),
                Stock.name.ilike(search_pattern)
            )
        )
    if with_prices:
        count_query = count_query.where(Stock.current_price > 0, Stock.previous_close > 0)
    
    count_result = await db.execute(count_query)
    total_count = count_result.scalar()
    
    # Apply ordering and pagination
    query = query.order_by(Stock.symbol).limit(page_size).offset(offset)
    
    # Execute query
    result = await db.execute(query)
    stocks = result.scalars().all()
    
    if not stocks:
        logger.warning("No stocks available in database")
        return []
    
    results = []
    for stock in stocks:
        try:
            # If with_prices is True, skip stocks without price data
            if with_prices and (stock.current_price <= 0 or stock.previous_close <= 0):
                continue
            
            # Calculate circuit data and change percent if we have prices
            if stock.current_price > 0 and stock.previous_close > 0:
                circuit_data = calculate_circuit_proximity(
                    current_price=stock.current_price,
                    previous_close=stock.previous_close
                )
                change_percent = ((stock.current_price - stock.previous_close) / stock.previous_close) * 100
            else:
                # Default values for stocks without price data
                circuit_data = {
                    "current_price": 0.0,
                    "previous_close": 0.0,
                    "risk_level": "low",
                    "direction": "neutral",
                    "change_percent": 0.0,
                    "distance_to_closest": 0.0,
                    "closest_limit": 5.0,
                    "circuit_limits": {}
                }
                change_percent = 0.0
            
            results.append({
                "symbol": stock.symbol,
                "name": stock.name,
                "current_price": stock.current_price if stock.current_price > 0 else 0.0,
                "previous_close": stock.previous_close if stock.previous_close > 0 else 0.0,
                "change_percent": round(change_percent, 2),
                "volume": stock.volume,
                "circuit_proximity": circuit_data,
            })
        except Exception as e:
            logger.error(f"Error processing stock {stock.symbol}: {e}")
            continue
    
    # Calculate pagination metadata
    total_pages = (total_count + page_size - 1) // page_size  # Ceiling division
    has_next = page < total_pages
    has_prev = page > 1
    
    return {
        "data": results,
        "total": total_count,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": has_next,
        "has_prev": has_prev,
    }


@router.get("/stocks/{symbol}", response_model=StockDetailResponse)
async def get_stock(symbol: str, db: AsyncSession = Depends(get_db)):
    """Get detailed stock information from NSE (real-time data)"""
    
    logger.info(f"")
    logger.info(f"{'#'*80}")
    logger.info(f"🔷 API ENDPOINT HIT: GET /api/v1/stocks/{symbol}")
    logger.info(f"{'#'*80}")
    
    # Try to fetch fresh data from NSE
    stock = await get_stock_detail(symbol)
    
    if stock:
        logger.info(f"✅ NSE DATA RECEIVED - Processing indicators and circuits...")
        
        # Successfully fetched from NSE
        # Update database with fresh data
        try:
            await update_stock_in_db(db, symbol, stock)
            logger.info(f"💾 Database updated with latest prices")
        except Exception as e:
            logger.warning(f"Could not update database for {symbol}: {e}")
        
        circuit_data = calculate_circuit_proximity(
            current_price=stock["current_price"],
            previous_close=stock["previous_close"]
        )
        logger.info(f"⚡ Circuit Analysis: Risk={circuit_data.get('risk_level', 'N/A')}, Distance=₹{circuit_data.get('distance_to_closest', 0):.2f}")
        
        indicators = calculate_indicators(stock["historical_data"])
        logger.info(f"📊 Technical Indicators: RSI={indicators.get('rsi', 'N/A'):.2f}, Trend={indicators.get('trend', 'N/A')}")
        
        logger.info(f"")
        logger.info(f"✅ RESPONSE READY - Returning stock detail to frontend")
        logger.info(f"{'#'*80}")
        logger.info(f"")
        
        return {
            "symbol": stock["symbol"],
            "name": stock["name"],
            "current_price": stock["current_price"],
            "previous_close": stock["previous_close"],
            "change_percent": stock["change_percent"],
            "volume": stock["volume"],
            "volume_avg_20d": stock.get("volume_avg_20d", 0),
            "circuit_proximity": circuit_data,
            "indicators": indicators,
            "historical_data": stock.get("historical_data", []),
        }
    
    # NSE fetch failed - return error instead of fake data
    logger.error(f"❌ NSE FETCH FAILED for {symbol}")
    logger.info(f"{'#'*80}")
    logger.info(f"")
    
    # Check if stock exists in database (for better error message)
    from app.services.stock_initializer import get_stock_from_db
    db_stock = await get_stock_from_db(db, symbol)
    
    if db_stock:
        # Stock exists but no real-time data available
        raise HTTPException(
            status_code=503,  # Service Unavailable
            detail={
                "error": "Real-time data unavailable",
                "message": f"Stock '{symbol}' ({db_stock.name}) exists but NSE data is currently unavailable. Please try again later.",
                "symbol": symbol,
                "name": db_stock.name,
                "suggestion": "The NSE API may be temporarily down or rate-limited. Try another stock or wait a few minutes."
            }
        )
    else:
        # Stock not in database at all
        raise HTTPException(
            status_code=404, 
            detail={
                "error": "Stock not found",
                "message": f"Stock '{symbol}' not found. It may not be listed on NSE or the symbol is incorrect.",
                "symbol": symbol,
                "suggestion": "Check the symbol spelling or use the stock list to find the correct symbol."
            }
        )
