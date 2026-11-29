"""Shopper turn orchestration schemas."""

from decimal import Decimal
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from moolya.schemas.comparison import RankedProduct
from moolya.schemas.intent import ShoppingIntent
from moolya.schemas.product import NormalizedProductOffer
from moolya.schemas.query_plan import QueryPlan


class ShopperTurnRequest(BaseModel):
    """Unified shopper interaction turn payload."""

    query: Optional[str] = Field(default=None, description="Raw text query from user.")
    transcript: Optional[str] = Field(default=None, description="Pre-transcribed voice text if available.")
    language: str = Field(default="hi-IN", description="Customer language ('hi-IN', 'hinglish', 'en-IN').")
    session_id: Optional[str] = Field(default=None, description="Active shopping session UUID.")
    budget_max: Optional[Decimal] = Field(default=None, gt=0, description="Optional maximum budget override.")
    request_voice: bool = Field(default=False, description="Whether to generate audio bytes for spoken response.")


class ComparisonGroup(BaseModel):
    """Categorized comparison results separating exact-SKU merchant offers from distinct model alternatives."""

    same_product_merchant_comparisons: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Identical products offered by multiple merchants, highlighting the lowest available price.",
    )
    different_product_alternatives: List[RankedProduct] = Field(
        default_factory=list,
        description="Ranked comparison of different product models matching user priorities.",
    )


class ShopperTurnResponse(BaseModel):
    """Complete response returned for a customer shopping turn."""

    turn_id: str
    session_id: str
    original_query: str
    transcript: Optional[str] = None
    intent: ShoppingIntent
    query_plan: QueryPlan
    provider_availability: List[Dict[str, Any]]
    total_offers_retrieved: int
    filtered_out_count: int = 0
    is_demo_mode: bool
    comparison_groups: ComparisonGroup
    ranked_recommendations: List[RankedProduct]
    explanation: str = Field(..., description="Grounded natural-language explanation of options.")
    retrieval_timestamps: Dict[str, str]
    missing_information: List[str] = Field(default_factory=list)
    audio_base64: Optional[str] = Field(default=None, description="Base64-encoded audio if voice was requested.")
    safe_redirect_base_url: str = "/api/v1/shopper/redirect"
