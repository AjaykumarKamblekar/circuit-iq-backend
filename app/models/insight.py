"""Insight database models"""

from sqlalchemy import Column, String, Float, DateTime, Integer, Text
from sqlalchemy.sql import func
from app.db.base import Base


class Insight(Base):
    """AI-generated insight model"""
    
    __tablename__ = "insights"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), index=True, nullable=False)
    explanation = Column(Text, nullable=False)
    circuit_risk_level = Column(String(20))
    technical_score = Column(Float)
    sentiment_score = Column(Float)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
