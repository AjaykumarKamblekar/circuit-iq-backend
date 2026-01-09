"""Scoring utilities"""

from typing import Dict


def normalize_score(value: float, min_val: float, max_val: float) -> float:
    """Normalize value to 0-100 scale"""
    
    if max_val == min_val:
        return 50.0
    
    normalized = ((value - min_val) / (max_val - min_val)) * 100
    return max(0.0, min(100.0, round(normalized, 2)))


def calculate_composite_score(
    technical_score: float,
    sentiment_score: float,
    weights: Dict[str, float] = None,
) -> float:
    """Calculate weighted composite score"""
    
    if weights is None:
        weights = {
            "technical": 0.6,
            "sentiment": 0.4,
        }
    
    # Normalize sentiment score from -100:100 to 0:100
    normalized_sentiment = (sentiment_score + 100) / 2
    
    composite = (
        technical_score * weights["technical"] +
        normalized_sentiment * weights["sentiment"]
    )
    
    return round(composite, 2)


def risk_score_from_volatility(volatility: float, avg_volatility: float = 50.0) -> str:
    """Calculate risk level from volatility"""
    
    ratio = volatility / avg_volatility if avg_volatility > 0 else 1.0
    
    if ratio >= 2.0:
        return "critical"
    elif ratio >= 1.5:
        return "high"
    elif ratio >= 1.0:
        return "medium"
    else:
        return "low"
