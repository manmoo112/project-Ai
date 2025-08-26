"""
SuperAI Type Definitions
Core types and data structures for the AI system
"""

from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from datetime import datetime


class TaskType(Enum):
    """Types of AI tasks."""
    GENERAL = "general"
    CODE = "code"
    CREATIVE = "creative"
    ANALYSIS = "analysis"
    SEARCH = "search"
    PRODUCT_SEARCH = "product_search"


class AIRequest(BaseModel):
    """Request to the AI system."""
    message: str
    session_id: str
    task_type: Optional[TaskType] = TaskType.GENERAL
    context: Optional[Dict[str, Any]] = None
    max_tokens: Optional[int] = 500
    temperature: Optional[float] = 0.7
    
    class Config:
        use_enum_values = True


class AIResponse(BaseModel):
    """Response from the AI system."""
    content: str
    provider: str
    model: str
    tokens_used: Optional[int] = None
    response_time: Optional[float] = None
    timestamp: datetime = datetime.now()
    session_id: str
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ProductSearchResult(BaseModel):
    """Product search result."""
    title: str
    price: str
    url: str
    image_url: Optional[str] = None
    rating: Optional[str] = None
    source: str  # "flipkart", "amazon", etc.


class WebSearchResult(BaseModel):
    """Web search result."""
    title: str
    url: str
    snippet: str
    source: str = "web"
