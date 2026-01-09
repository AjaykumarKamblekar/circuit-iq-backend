"""Insight schemas"""

from pydantic import BaseModel


class InsightRequest(BaseModel):
    """Insight generation request"""
    symbol: str


class InsightResponse(BaseModel):
    """AI insight response"""
    symbol: str
    explanation: str
    circuit_risk_level: str
    technical_score: float
    sentiment_score: float
    generated_at: str
