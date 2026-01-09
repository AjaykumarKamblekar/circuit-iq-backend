"""GPT-powered stock analysis with news and sentiment"""

from typing import Dict, List, Optional
from datetime import datetime, timezone
import asyncio
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Try to import OpenAI
try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI library not installed. GPT analysis will be limited.")


async def analyze_stock_with_gpt(
    symbol: str,
    stock_data: Dict,
    circuit_data: Dict,
    indicators: Dict,
    news: List[Dict],
) -> Dict:
    """Perform comprehensive GPT analysis of stock with news and sentiment"""
    
    if not settings.OPENAI_API_KEY:
        raise Exception("OpenAI API key not configured. Please add OPENAI_API_KEY to your .env file.")
    
    if not OPENAI_AVAILABLE:
        raise Exception("OpenAI library not installed. Please run: pip install openai")
    
    try:
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Prepare context for GPT
        context = prepare_analysis_context(symbol, stock_data, circuit_data, indicators, news)
        
        # Call GPT API
        logger.info(f"Calling GPT API for {symbol} analysis...")
        
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": """You are CircuitIQ, an AI assistant analyzing Indian stock market data.

CRITICAL RULES:
1. NEVER provide price predictions or price targets
2. NEVER give buy/sell/hold recommendations
3. NEVER provide investment advice
4. ONLY provide factual technical analysis and context
5. Always include disclaimer about consulting financial advisors

Focus on:
- Circuit limit proximity analysis
- Technical indicator interpretation
- News sentiment context
- Risk assessment based on volatility

Always remind users this is for informational purposes only."""
                },
                {
                    "role": "user",
                    "content": context
                }
            ],
            temperature=0.7,
            max_tokens=1000,
        )
        
        explanation = response.choices[0].message.content
        
        # Calculate scores
        technical_score = calculate_technical_score(indicators)
        sentiment_score = calculate_sentiment_score(news)
        
        logger.info(f"GPT analysis completed for {symbol}")
        
        return {
            "symbol": symbol,
            "explanation": explanation,
            "circuit_risk_level": circuit_data["risk_level"],
            "technical_score": technical_score,
            "sentiment_score": sentiment_score,
            "news_analyzed": len(news),
            "generated_at": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "powered_by": "OpenAI GPT"
        }
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error in GPT analysis for {symbol}: {error_msg}")
        
        # Check for specific error types and provide helpful messages
        if "insufficient_quota" in error_msg or "429" in error_msg:
            raise Exception("OpenAI API quota exceeded. Please check your billing at https://platform.openai.com/account/billing or disable OPENAI_API_KEY in .env for technical-only analysis.")
        elif "invalid_api_key" in error_msg or "401" in error_msg:
            raise Exception("Invalid OpenAI API key. Please check your OPENAI_API_KEY in .env file.")
        elif "rate_limit" in error_msg:
            raise Exception("OpenAI rate limit reached. Please wait a moment and try again, or upgrade your OpenAI plan.")
        else:
            # Generic error - don't return fake data
            raise Exception(f"Analysis failed: {error_msg}")


def prepare_analysis_context(
    symbol: str,
    stock_data: Dict,
    circuit_data: Dict,
    indicators: Dict,
    news: List[Dict],
) -> str:
    """Prepare context for GPT analysis"""
    
    # News summary
    news_context = "No recent news available."
    if news:
        positive = sum(1 for n in news if n.get("sentiment") == "positive")
        negative = sum(1 for n in news if n.get("sentiment") == "negative")
        neutral = sum(1 for n in news if n.get("sentiment") == "neutral")
        
        news_titles = "\n".join([f"- {n['title']} ({n.get('sentiment', 'neutral')})" for n in news[:5]])
        news_context = f"""Recent News Sentiment:
- Positive articles: {positive}
- Negative articles: {negative}
- Neutral articles: {neutral}

Top Headlines:
{news_titles}"""
    
    context = f"""Analyze the following stock data for {symbol} ({stock_data.get('name', 'N/A')}):

**Current Market Data:**
- Current Price: ₹{stock_data['current_price']:.2f}
- Previous Close: ₹{stock_data['previous_close']:.2f}
- Change: {circuit_data['change_percent']:.2f}% ({circuit_data['direction']})
- Volume: {stock_data['volume']:,}
- Sector: {stock_data.get('sector', 'Unknown')}

**Circuit Analysis:**
- Risk Level: {circuit_data['risk_level'].upper()}
- Closest Limit: {circuit_data['closest_limit']}%
- Distance to Limit: ₹{circuit_data['distance_to_closest']:.2f}

**Technical Indicators:**
- RSI (14): {indicators['rsi']:.2f} {"(Overbought)" if indicators['rsi'] > 70 else "(Oversold)" if indicators['rsi'] < 30 else "(Neutral)"}
- VWAP: ₹{indicators['vwap']:.2f}
- SMA 20: ₹{indicators['sma_20']:.2f}
- SMA 50: ₹{indicators['sma_50']:.2f}
- Volume Ratio: {indicators['volume_ratio']:.2f}x (vs 20-day avg)
- Volatility: {indicators['volatility']:.2f}
- Trend: {indicators['trend'].upper()}

**News & Sentiment:**
{news_context}

Please provide:
1. Technical analysis summary
2. Circuit risk assessment
3. News sentiment impact
4. Key observations and patterns
5. Risk factors to monitor

Remember: NO price predictions, NO investment advice, NO buy/sell recommendations."""
    
    return context


# NOTE: Fallback analysis has been removed to enforce "no fake data" policy
# If OpenAI is unavailable, the system will return an error instead of fake analysis


def calculate_technical_score(indicators: Dict) -> float:
    """Calculate overall technical score (0-100)"""
    score = 50.0  # Neutral baseline
    
    rsi = indicators["rsi"]
    trend = indicators["trend"]
    volume_ratio = indicators["volume_ratio"]
    
    # RSI contribution
    if rsi > 70:
        score -= 15  # Overbought
    elif rsi < 30:
        score += 15  # Oversold (potential reversal)
    
    # Trend contribution
    if trend == "bullish":
        score += 20
    elif trend == "bearish":
        score -= 20
    
    # Volume contribution
    if volume_ratio > 2.0:
        score += 10  # High interest
    elif volume_ratio < 0.5:
        score -= 10  # Low interest
    
    return max(0, min(100, round(score, 2)))


def calculate_sentiment_score(news: List[Dict]) -> float:
    """Calculate overall sentiment score (-100 to +100)"""
    if not news:
        return 0.0
    
    total_score = sum(item.get("sentiment_score", 0) for item in news[:10])
    avg_score = total_score / min(len(news), 10)
    
    # Normalize to -100 to +100
    return round(avg_score * 100, 2)
