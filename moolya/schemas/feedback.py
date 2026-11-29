"""Shopper feedback schemas."""

from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class FeedbackRequest(BaseModel):
    """Feedback payload from shopper."""

    search_id: str = Field(..., description="Search ID to associate feedback with.")
    session_id: Optional[str] = Field(default=None, description="Active session ID.")
    product_entity_id: Optional[str] = Field(default=None, description="ID of product offer receiving feedback.")
    rating: Optional[int] = Field(default=None, ge=1, le=5, description="1 to 5 star rating.")
    feedback_type: str = Field(
        ...,
        description="Category: 'relevant', 'not_relevant', 'price_incorrect', 'out_of_budget', 'purchased', 'clicked_out'.",
    )
    comments: Optional[str] = Field(default=None, max_length=1000, description="User comments or critique.")


class FeedbackResponse(BaseModel):
    """Feedback confirmation response."""

    status: str = "success"
    message: str = "Feedback recorded successfully."
    recorded_at: datetime = Field(default_factory=utc_now)
