"""GPT Analysis endpoints"""

from fastapi import APIRouter, HTTPException
from app.services.market_data import get_stock_detail
from app.services.news_pipeline import get_news_for_stock
from app.services.circuits import calculate_circuit_proximity
from app.services.indicators import calculate_indicators
from app.services.gpt_analyzer import analyze_stock_with_gpt
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/analyze/{symbol}")
async def analyze_stock(symbol: str):
    """
    Perform comprehensive GPT analysis on a stock
    
    This endpoint:
    - Fetches real-time NSE data
    - Analyzes technical indicators
    - Reads and analyzes news sentiment
    - Uses GPT to generate comprehensive insights
    """
    
    try:
        logger.info(f"")
        logger.info(f"{'#'*80}")
        logger.info(f"🤖 API ENDPOINT HIT: POST /api/v1/analyze/{symbol}")
        logger.info(f"{'#'*80}")
        logger.info(f"🧠 Starting comprehensive GPT analysis for {symbol}...")
        
        # Fetch stock data
        stock = await get_stock_detail(symbol)
        if not stock:
            logger.error(f"❌ Stock data not available for {symbol}")
            logger.info(f"{'#'*80}")
            logger.info(f"")
            raise HTTPException(
                status_code=404, 
                detail=f"Stock data not available for {symbol}"
            )
        
        # Validate we have real data (not placeholder/fake data)
        if stock["current_price"] <= 0 or stock["previous_close"] <= 0:
            logger.error(f"❌ Invalid stock data for {symbol}: price={stock['current_price']}, prev_close={stock['previous_close']}")
            logger.info(f"{'#'*80}")
            logger.info(f"")
            raise HTTPException(
                status_code=422,  # Unprocessable Entity
                detail={
                    "error": "Invalid stock data",
                    "message": f"Stock '{symbol}' has invalid price data. Analysis requires real-time prices.",
                    "symbol": symbol,
                    "suggestion": "This stock may not be actively traded or data is unavailable. Try another stock."
                }
            )
        
        logger.info(f"✅ Stock data fetched: {stock['name']} @ ₹{stock['current_price']}")
        
        # Calculate circuit proximity
        circuit_data = calculate_circuit_proximity(
            current_price=stock["current_price"],
            previous_close=stock["previous_close"]
        )
        logger.info(f"⚡ Circuit analysis complete: Risk={circuit_data.get('risk_level')}")
        
        # Calculate technical indicators
        indicators = calculate_indicators(stock["historical_data"])
        logger.info(f"📊 Technical indicators calculated: RSI={indicators.get('rsi', 0):.2f}")
        
        # Fetch news with company name for better search results
        logger.info(f"📰 Fetching news for {symbol} ({stock.get('name', symbol)})...")
        news = await get_news_for_stock(
            symbol=symbol, 
            limit=10,
            company_name=stock.get('name', symbol)
        )
        logger.info(f"📰 Found {len(news)} news articles")
        
        # Perform GPT analysis
        logger.info(f"🤖 Calling OpenAI GPT for analysis...")
        analysis = await analyze_stock_with_gpt(
            symbol=symbol,
            stock_data=stock,
            circuit_data=circuit_data,
            indicators=indicators,
            news=news,
        )
        
        logger.info(f"")
        logger.info(f"✅ ANALYSIS COMPLETE for {symbol}")
        logger.info(f"   Technical Score: {analysis.get('technical_score', 0)}/100")
        logger.info(f"   Sentiment Score: {analysis.get('sentiment_score', 0)}/100")
        logger.info(f"{'#'*80}")
        logger.info(f"")
        
        return {
            "success": True,
            "symbol": symbol,
            "analysis": analysis,
            "stock_data": {
                "current_price": stock["current_price"],
                "change_percent": stock["change_percent"],
                "volume": stock["volume"],
            },
            "circuit_risk": circuit_data["risk_level"],
            "news_count": len(news),
            "news": news,  # Include full news articles for frontend display
        }
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        logger.error(f"❌ Error analyzing {symbol}: {error_msg}")
        logger.info(f"{'#'*80}")
        logger.info(f"")
        
        # Return structured error response
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Analysis failed",
                "message": error_msg,
                "symbol": symbol,
                "suggestion": "Please try again or select another stock"
            }
        )
