"""Search request and response schemas."""

from decimal import Decimal
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from moolya.schemas.intent import ShoppingIntent
from moolya.schemas.product import NormalizedProductOffer


class SearchRequest(BaseModel):
    """Request for searching products across active providers."""

    query: str = Field(..., min_length=2, max_length=1000, description="User search query in any supported language.")
    session_id: Optional[str] = Field(default=None, description="Active shopping session ID.")
    min_price: Optional[Decimal] = Field(default=None, description="Optional minimum price filter.")
    max_price: Optional[Decimal] = Field(default=None, description="Optional maximum price filter.")
    brand: Optional[str] = Field(default=None, description="Optional brand filter.")
    category: Optional[str] = Field(default=None, description="Optional category filter.")


class SearchResponse(BaseModel):
    """Response containing retrieved normalized product offers."""

    search_id: str
    session_id: Optional[str] = None
    query: str
    intent: Optional[ShoppingIntent] = None
    results: List[NormalizedProductOffer]
    total_found: int
    providers_contacted: List[str]
    providers_failed: List[str] = Field(default_factory=list)
