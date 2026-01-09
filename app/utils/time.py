"""Time utilities"""

from datetime import datetime, time
from typing import Optional
import pytz


IST = pytz.timezone("Asia/Kolkata")
MARKET_OPEN = time(9, 15)  # 9:15 AM IST
MARKET_CLOSE = time(15, 30)  # 3:30 PM IST


def get_ist_now() -> datetime:
    """Get current time in IST"""
    return datetime.now(IST)


def is_market_open(dt: Optional[datetime] = None) -> bool:
    """Check if market is currently open"""
    
    if dt is None:
        dt = get_ist_now()
    else:
        dt = dt.astimezone(IST)
    
    # Check if weekday (Monday=0, Sunday=6)
    if dt.weekday() >= 5:  # Saturday or Sunday
        return False
    
    # Check if within market hours
    current_time = dt.time()
    return MARKET_OPEN <= current_time <= MARKET_CLOSE


def get_next_market_open() -> datetime:
    """Get next market open time"""
    
    now = get_ist_now()
    
    # If market is currently open, return now
    if is_market_open(now):
        return now
    
    # Calculate next market open
    next_day = now
    
    while True:
        # Move to next day
        next_day = next_day.replace(hour=9, minute=15, second=0, microsecond=0)
        
        if next_day <= now:
            next_day = next_day.replace(day=next_day.day + 1)
        
        # Skip weekends
        if next_day.weekday() < 5:  # Monday to Friday
            return next_day
        
        next_day = next_day.replace(day=next_day.day + 1)
