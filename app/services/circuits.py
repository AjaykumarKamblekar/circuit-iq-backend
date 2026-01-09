"""Circuit limit calculations"""

from typing import Dict
from app.core.config import settings


def calculate_circuit_proximity(
    current_price: float,
    previous_close: float,
) -> Dict:
    """Calculate proximity to circuit limits"""
    
    change_percent = ((current_price - previous_close) / previous_close) * 100
    
    # Determine direction
    direction = "up" if change_percent > 0 else "down" if change_percent < 0 else "neutral"
    
    # Calculate distances to each circuit limit
    circuit_distances = {}
    closest_limit = None
    min_distance = float('inf')
    
    for limit in settings.CIRCUIT_LIMITS:
        upper_limit = previous_close * (1 + limit / 100)
        lower_limit = previous_close * (1 - limit / 100)
        
        if change_percent >= 0:
            distance = abs(current_price - upper_limit)
            proximity_percent = (current_price / upper_limit) * 100
        else:
            distance = abs(current_price - lower_limit)
            proximity_percent = (current_price / lower_limit) * 100
        
        circuit_distances[f"{int(limit)}%"] = {
            "limit_percent": limit,
            "upper_price": round(upper_limit, 2),
            "lower_price": round(lower_limit, 2),
            "distance": round(distance, 2),
            "proximity_percent": round(proximity_percent, 2),
        }
        
        if distance < min_distance:
            min_distance = distance
            closest_limit = limit
    
    # Calculate risk level
    abs_change = abs(change_percent)
    if abs_change >= 15:
        risk_level = "critical"
    elif abs_change >= 8:
        risk_level = "high"
    elif abs_change >= 4:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    return {
        "current_price": current_price,
        "previous_close": previous_close,
        "change_percent": round(change_percent, 2),
        "direction": direction,
        "closest_limit": closest_limit,
        "distance_to_closest": round(min_distance, 2),
        "risk_level": risk_level,
        "circuit_limits": circuit_distances,
    }
