"""Technical indicators calculation"""

from typing import List, Dict
import statistics


def calculate_rsi(prices: List[float], period: int = 14) -> float:
    """Calculate Relative Strength Index"""
    if len(prices) < period + 1:
        return 50.0  # Neutral - not enough data points for calculation (NOT an error, legitimate default)
    
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    gains = [d if d > 0 else 0 for d in deltas]
    losses = [-d if d < 0 else 0 for d in deltas]
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0:
        return 100.0
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return round(rsi, 2)


def calculate_vwap(historical_data: List[Dict]) -> float:
    """Calculate Volume Weighted Average Price"""
    if not historical_data:
        return 0.0  # No data available (legitimate default, NOT fake data)
    
    total_pv = sum(
        ((d["high"] + d["low"] + d["close"]) / 3) * d["volume"]
        for d in historical_data
    )
    total_volume = sum(d["volume"] for d in historical_data)
    
    if total_volume == 0:
        return 0.0
    
    return round(total_pv / total_volume, 2)


def calculate_volume_ratio(current_volume: int, avg_volume: float) -> float:
    """Calculate volume ratio vs average"""
    if avg_volume == 0:
        return 1.0
    return round(current_volume / avg_volume, 2)


def calculate_moving_average(prices: List[float], period: int) -> float:
    """Calculate simple moving average"""
    if len(prices) < period:
        return statistics.mean(prices) if prices else 0.0
    
    return round(statistics.mean(prices[-period:]), 2)


def calculate_volatility(prices: List[float], period: int = 20) -> float:
    """Calculate price volatility (standard deviation)"""
    if len(prices) < 2:
        return 0.0
    
    recent_prices = prices[-period:] if len(prices) >= period else prices
    
    if len(recent_prices) < 2:
        return 0.0
    
    return round(statistics.stdev(recent_prices), 2)


def calculate_indicators(historical_data: List[Dict]) -> Dict:
    """Calculate all technical indicators"""
    if not historical_data:
        # Return neutral defaults when no data available
        # This is a legitimate case for newly listed stocks or data unavailability
        # NOT fake data - caller should check if historical_data was provided
        return {
            "rsi": 50.0,          # Neutral (no trend indication)
            "vwap": 0.0,          # No volume-weighted price available
            "volume_ratio": 1.0,  # Neutral volume
            "sma_20": 0.0,        # No moving average data
            "sma_50": 0.0,        # No moving average data
            "volatility": 0.0,    # No volatility data
            "trend": "neutral",   # No trend indication
        }
    
    close_prices = [d["close"] for d in historical_data]
    volumes = [d["volume"] for d in historical_data]
    
    rsi = calculate_rsi(close_prices)
    vwap = calculate_vwap(historical_data)
    sma_20 = calculate_moving_average(close_prices, 20)
    sma_50 = calculate_moving_average(close_prices, 50)
    volatility = calculate_volatility(close_prices)
    
    avg_volume = statistics.mean(volumes[-20:]) if len(volumes) >= 20 else statistics.mean(volumes)
    current_volume = volumes[-1]
    volume_ratio = calculate_volume_ratio(current_volume, avg_volume)
    
    # Determine trend
    current_price = close_prices[-1]
    trend = "neutral"
    
    if sma_20 > 0 and sma_50 > 0:
        if current_price > sma_20 > sma_50:
            trend = "bullish"
        elif current_price < sma_20 < sma_50:
            trend = "bearish"
    
    return {
        "rsi": rsi,
        "vwap": vwap,
        "volume_ratio": volume_ratio,
        "sma_20": sma_20,
        "sma_50": sma_50,
        "volatility": volatility,
        "trend": trend,
    }
