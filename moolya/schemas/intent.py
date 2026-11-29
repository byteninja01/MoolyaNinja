"""Shopping intent Pydantic models."""

from decimal import Decimal
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, model_validator


class ShoppingIntent(BaseModel):
    """Structured extraction of customer intent from natural language input.

    Supports English, Hindi, and Hinglish queries.
    Never invents preferences not present or implied in the user input.
    """

    category: str = Field(
        ...,
        description="Standardized product category (e.g., 'smartphone', 'laptop', 'audio_headphones').",
    )
    product_type: Optional[str] = Field(
        default=None,
        description="Specific subtype if mentioned (e.g., 'android smartphone', 'gaming laptop', 'anc earbuds').",
    )
    budget_min: Optional[Decimal] = Field(
        default=None,
        description="Minimum budget limit if specified.",
    )
    budget_max: Optional[Decimal] = Field(
        default=None,
        description="Maximum budget ceiling.",
    )
    currency: str = Field(
        default="INR",
        description="Currency code, defaults to INR for India-first platform.",
    )
    brand_preferences: List[str] = Field(
        default_factory=list,
        description="Preferred brands mentioned by customer (e.g., ['Samsung', 'OnePlus']).",
    )
    hard_constraints: List[str] = Field(
        default_factory=list,
        description="List of strict non-negotiable constraints (e.g., ['budget_max', 'min_ram_8gb', 'brand_apple']).",
    )
    soft_preferences: List[str] = Field(
        default_factory=list,
        description="Negotiable preferences/features (e.g., ['fast_charging', 'amoled_display', 'compact_size']).",
    )
    priorities: Dict[str, float] = Field(
        default_factory=dict,
        description="Normalized priority weights summing up to 1.0 (e.g., {'camera': 0.40, 'battery': 0.35, 'performance': 0.25}).",
    )
    excluded_attributes: List[str] = Field(
        default_factory=list,
        description="Explicitly rejected or avoided features/brands (e.g., ['refurbished', 'chinese_brands']).",
    )
    language: str = Field(
        default="en-IN",
        description="Detected input language code ('en-IN', 'hi-IN', 'hinglish').",
    )
    search_query: str = Field(
        ...,
        description="Synthesized clean search query for provider catalog lookup.",
    )
    clarification_requirements: List[str] = Field(
        default_factory=list,
        description="Questions to ask user if critical parameters (like budget or intended usage) are ambiguous.",
    )

    @model_validator(mode="after")
    def validate_budget_and_priorities(self) -> "ShoppingIntent":
        # Validate budget_min <= budget_max if both provided
        if self.budget_min is not None and self.budget_max is not None:
            if self.budget_min > self.budget_max:
                raise ValueError("budget_min cannot be greater than budget_max")

        # Normalize priority weights to sum to 1.0 if not empty
        if self.priorities:
            total = sum(self.priorities.values())
            if total > 0:
                self.priorities = {k: round(v / total, 4) for k, v in self.priorities.items()}

        return self


class IntentExtractionRequest(BaseModel):
    """Request payload for intent extraction."""

    query: str = Field(..., min_length=2, max_length=1000, description="Customer request in English, Hindi, or Hinglish.")
    session_id: Optional[str] = Field(default=None, description="Optional shopping session tracking id.")
    preferred_currency: str = Field(default="INR", description="Preferred currency code.")


class IntentExtractionResponse(BaseModel):
    """Response payload for intent extraction."""

    intent: ShoppingIntent
    raw_query: str
    extraction_latency_ms: float
    model_used: str
