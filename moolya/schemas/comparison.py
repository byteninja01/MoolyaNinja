"""Product comparison and ranking Pydantic models."""

from decimal import Decimal
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from moolya.schemas.intent import ShoppingIntent
from moolya.schemas.product import NormalizedProductOffer


class PriceBreakdown(BaseModel):
    """Detailed price calculation breakdown.

    effective_price = listed_price + shipping_cost + mandatory_fees - verified_discounts
    Uses exact Decimal and integer paise representation.
    """

    listed_price: Decimal = Field(..., description="Base merchant listing price.")
    shipping_cost: Optional[Decimal] = Field(default=None, description="Explicit shipping charge, None if unknown.")
    shipping_known: bool = Field(default=True, description="False if shipping cost is unverified/unknown.")
    mandatory_fees: Decimal = Field(default=Decimal("0.00"), description="Packaging or mandatory regulatory fees.")
    verified_discounts: Decimal = Field(default=Decimal("0.00"), description="Verified instant bank or coupon discounts.")
    effective_price: Decimal = Field(..., description="Final true cost to customer.")
    effective_price_paise: int = Field(..., description="Cost in integer paise to avoid precision errors.")
    currency: str = Field(default="INR", description="Currency ISO code.")


class MerchantOffer(BaseModel):
    """Specific offer from one retailer for a given product entity."""

    provider: str
    provider_product_id: str
    product_url: str
    affiliate_url: Optional[str] = None
    price_breakdown: PriceBreakdown
    card_offer_text: Optional[str] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    availability: Optional[str] = "in_stock"
    image_url: Optional[str] = None
    data_source: str = "demo_catalog"


class RankedProduct(BaseModel):
    """Ranked resolved product candidate against customer intent."""

    entity_id: str = Field(..., description="Canonical resolved identifier (e.g. brand-model-variant hash).")
    title: str = Field(..., description="Standardized product title.")
    brand: str = Field(..., description="Standardized brand.")
    model: str = Field(..., description="Standardized model.")
    category: str = Field(..., description="Standardized category.")
    variant_attributes: Dict[str, Any] = Field(default_factory=dict, description="Unique variant specs (RAM, Storage, etc.).")
    best_offer: MerchantOffer = Field(..., description="Lowest effective-price or best available merchant offer.")
    all_merchant_offers: List[MerchantOffer] = Field(
        default_factory=list,
        description="Exact-product merchant comparisons (same product model across different retailers).",
    )
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Overall match score (0 to 100).")
    priority_scores: Dict[str, float] = Field(
        default_factory=dict,
        description="Component scores for each user priority (camera, battery, etc.).",
    )
    match_reasons: List[str] = Field(default_factory=list, description="Positive explanations for why this product matches.")
    missing_specifications: List[str] = Field(
        default_factory=list,
        description="Product attributes marked as unknown/unverified (never hallucinated).",
    )
    evidence: Dict[str, Any] = Field(default_factory=dict, description="Audit trail of verified specs.")
    compatible_with_constraints: bool = Field(default=True, description="Whether product satisfied all hard constraints.")


class ComparisonRequest(BaseModel):
    """Request payload for comparing and ranking products."""

    query: Optional[str] = Field(default=None, description="Natural language query if re-extracting intent.")
    search_id: Optional[str] = Field(default=None, description="ID of previously executed search.")
    intent: Optional[ShoppingIntent] = Field(default=None, description="Pre-extracted structured intent.")
    product_offers: Optional[List[NormalizedProductOffer]] = Field(
        default=None,
        description="Optional list of candidate offers to compare directly.",
    )


class ComparisonResponse(BaseModel):
    """Complete product comparison and ranking response."""

    search_id: str
    session_id: Optional[str] = None
    intent: ShoppingIntent
    ranked_products: List[RankedProduct]
    filtered_out_count: int
    total_candidates: int
    insights: List[str] = Field(default_factory=list, description="Key actionable shopping insights for customer.")
