"""News schemas"""

from pydantic import BaseModel
from typing import List


class NewsResponse(BaseModel):
    """News article response"""
    id: str
    title: str
    summary: str
    url: str
    published_at: str
    source: str
    symbols: List[str]
    sentiment: str
    sentiment_score: float
    category: str
