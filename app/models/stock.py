"""Stock database models"""

from sqlalchemy import Column, String, Float, BigInteger, DateTime, Integer, Boolean
from sqlalchemy.sql import func
from app.db.base import Base


class Stock(Base):
    """Stock model"""
    
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    sector = Column(String(100))
    isin = Column(String(20))  # ISIN number for reference
    current_price = Column(Float, default=0.0)
    previous_close = Column(Float, default=0.0)
    volume = Column(BigInteger, default=0)
    volume_avg_20d = Column(BigInteger, default=0)
    is_active = Column(Boolean, default=True)  # Track if stock is active for trading
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class StockHistory(Base):
    """Stock historical data model"""
    
    __tablename__ = "stock_history"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), index=True, nullable=False)
    date = Column(DateTime(timezone=True), index=True, nullable=False)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(BigInteger)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
