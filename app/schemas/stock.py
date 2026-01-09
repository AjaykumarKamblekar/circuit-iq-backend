"""Stock schemas"""

from pydantic import BaseModel
from typing import List, Dict, Optional


class CircuitProximity(BaseModel):
    """Circuit proximity data"""
    current_price: float
    previous_close: float
    change_percent: float
    direction: str
    closest_limit: Optional[float]
    distance_to_closest: float
    risk_level: str
    circuit_limits: Dict


class StockResponse(BaseModel):
    """Stock list response"""
    symbol: str
    name: str
    current_price: float
    previous_close: float
    change_percent: float
    volume: int
    circuit_proximity: CircuitProximity


class HistoricalData(BaseModel):
    """Historical OHLCV data"""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class Indicators(BaseModel):
    """Technical indicators"""
    rsi: float
    vwap: float
    volume_ratio: float
    sma_20: float
    sma_50: float
    volatility: float
    trend: str


class StockDetailResponse(BaseModel):
    """Detailed stock response"""
    symbol: str
    name: str
    current_price: float
    previous_close: float
    change_percent: float
    volume: int
    volume_avg_20d: int
    circuit_proximity: CircuitProximity
    indicators: Indicators
    historical_data: List[HistoricalData]
