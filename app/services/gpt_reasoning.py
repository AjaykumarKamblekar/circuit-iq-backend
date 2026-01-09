"""Technical analysis and insights - Real data only"""

from typing import Dict, List
from datetime import datetime, timezone
from app.core.logging import get_logger

logger = get_logger(__name__)


SYSTEM_PROMPT = """You are CircuitIQ, an AI assistant analyzing Indian stock market data.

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


def generate_technical_insight(
    symbol: str,
    circuit_data: Dict,
    indicators: Dict,
    news_summary: str,
) -> str:
    """Generate technical analysis insight based on real data"""
    
    risk_level = circuit_data["risk_level"]
    change_percent = circuit_data["change_percent"]
    direction = circuit_data["direction"]
    rsi = indicators["rsi"]
    trend = indicators["trend"]
    
    insight = f"""**Technical Analysis for {symbol}**

**Circuit Status:**
The stock is currently {direction} by {abs(change_percent):.2f}% from previous close. """
    
    if risk_level == "critical":
        insight += f"This represents a CRITICAL movement, approaching circuit limits. "
    elif risk_level == "high":
        insight += f"This is a HIGH-RISK movement with significant volatility. "
    elif risk_level == "medium":
        insight += f"This shows MODERATE movement within normal trading ranges. "
    else:
        insight += f"The price movement is within LOW-RISK normal ranges. "
    
    insight += f"\n\n**Technical Indicators:**\n"
    insight += f"- RSI: {rsi:.2f} "
    
    if rsi > 70:
        insight += "(indicating overbought conditions)\n"
    elif rsi < 30:
        insight += "(indicating oversold conditions)\n"
    else:
        insight += "(neutral range)\n"
    
    insight += f"- Current trend: {trend.upper()}\n"
    insight += f"- Volume ratio: {indicators['volume_ratio']}x average\n"
    insight += f"- SMA 20: ₹{indicators['sma_20']:.2f}\n"
    insight += f"- SMA 50: ₹{indicators['sma_50']:.2f}\n"
    insight += f"- Volatility: {indicators['volatility']:.2f}\n"
    
    if news_summary:
        insight += f"\n**News Context:**\n{news_summary}\n"
    else:
        insight += f"\n**News Context:**\nNo recent news available for analysis.\n"
    
    insight += f"""
**Risk Assessment:**
Based on technical indicators and circuit proximity, the stock shows {risk_level.upper()} risk levels. Monitor for potential circuit triggers if momentum continues.

**DISCLAIMER:** This analysis is for informational purposes only and does not constitute investment advice. Always consult with a qualified financial advisor before making investment decisions. Past performance does not guarantee future results."""
    
    return insight


async def generate_insight(
    symbol: str,
    stock_data: Dict,
    circuit_data: Dict,
    indicators: Dict,
    news: List[Dict],
) -> Dict:
    """Generate AI-powered insight"""
    
    # Create news summary
    news_summary = ""
    if news:
        sentiments = {"positive": 0, "negative": 0, "neutral": 0}
        for item in news[:5]:
            sentiments[item.get("sentiment", "neutral")] += 1
        
        news_summary = f"Recent news shows {sentiments['positive']} positive, {sentiments['negative']} negative, and {sentiments['neutral']} neutral articles."
    
    # Generate technical insight based on real data
    explanation = generate_technical_insight(
        symbol=symbol,
        circuit_data=circuit_data,
        indicators=indicators,
        news_summary=news_summary,
    )
    
    return {
        "symbol": symbol,
        "explanation": explanation,
        "circuit_risk_level": circuit_data["risk_level"],
        "technical_score": calculate_technical_score(indicators),
        "sentiment_score": calculate_sentiment_score(news),
        "generated_at": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
    }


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
