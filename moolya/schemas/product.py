"""Normalized product offer schema."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field, HttpUrl, field_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class NormalizedProductOffer(BaseModel):
    """Common normalized schema representing a product offer from any e-commerce provider."""

    provider: str = Field(..., description="Provider source identifier (e.g. 'demo_marketplace', 'amazon', 'flipkart').")
    provider_product_id: str = Field(..., description="Unique product ID within the provider platform (e.g. ASIN, FSN).")
    title: str = Field(..., description="Full standardized product title.")
    brand: str = Field(..., description="Canonical standardized brand name.")
    model: str = Field(..., description="Canonical model identifier.")
    category: str = Field(..., description="Canonical category (e.g. 'smartphone', 'laptop', 'audio_headphones').")
    variant_attributes: Dict[str, Any] = Field(
        default_factory=dict,
        description="Strict variant specifications that define SKU (e.g. {'ram': '8GB', 'storage': '128GB', 'color': 'Black'}).",
    )
    price: Decimal = Field(..., description="Base listed selling price in currency.")
    currency: str = Field(default="INR", description="ISO currency code, defaults to INR.")
    original_price: Optional[Decimal] = Field(default=None, description="Original list price / MRP before discounts.")
    card_offer_text: Optional[str] = Field(
        default=None,
        description="Explicit card discount text included in the retailer's listing.",
    )
    rating: Optional[float] = Field(default=None, ge=0.0, le=5.0, description="Customer rating on 5-point scale.")
    review_count: Optional[int] = Field(default=None, ge=0, description="Total verified review count.")
    shipping_cost: Optional[Decimal] = Field(default=None, description="Explicit shipping charge; None indicates unknown.")
    availability: Optional[str] = Field(default="in_stock", description="Availability state: 'in_stock', 'out_of_stock', 'pre_order', or None.")
    image_url: Optional[str] = Field(default=None, description="Safe product image URL.")
    product_url: str = Field(..., description="Direct link to product on merchant/retailer page.")
    affiliate_url: Optional[str] = Field(default=None, description="Tracking/affiliate redirected URL if configured.")
    fetched_at: datetime = Field(default_factory=utc_now, description="UTC timestamp of when this offer was fetched.")
    attribute_evidence: Dict[str, Any] = Field(
        default_factory=dict,
        description="Auditable trace of every verified specification and its source (e.g. {'camera': {'value': '50MP', 'source': 'specs_table'}}).",
    )
    data_source: str = Field(default="provider_api", description="Method of acquisition ('provider_api', 'partner_feed', 'demo_catalog').")

    # Optional hardware/spec identifiers for entity resolution
    gtin: Optional[str] = Field(default=None, description="Global Trade Item Number (UPC/EAN) if provided.")
    ean: Optional[str] = Field(default=None, description="European Article Number if provided.")
    mpn: Optional[str] = Field(default=None, description="Manufacturer Part Number if provided.")

    @field_validator("price", "original_price", "shipping_cost", mode="before")
    @classmethod
    def convert_to_decimal(cls, v: Any) -> Optional[Decimal]:
        if v is None:
            return None
        if isinstance(v, (int, float, str)):
            return Decimal(str(v)).quantize(Decimal("0.01"))
        return v
