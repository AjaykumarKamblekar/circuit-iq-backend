"""News database models"""

from sqlalchemy import Column, String, Float, DateTime, Integer, Text, ARRAY
from sqlalchemy.sql import func
from app.db.base import Base


class News(Base):
    """News article model"""
    
    __tablename__ = "news"
    
    id = Column(String(100), primary_key=True)
    title = Column(String(500), nullable=False)
    summary = Column(Text)
    url = Column(String(1000))
    published_at = Column(DateTime(timezone=True), index=True)
    source = Column(String(100))
    symbols = Column(ARRAY(String(20)))
    sentiment = Column(String(20))
    sentiment_score = Column(Float)
    category = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
