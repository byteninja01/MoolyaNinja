"""Schemas for Tanu Action Bridge briefs and handoff."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ActionBriefSchema(BaseModel):
    """Structured action brief prepared for Tanu handoff."""

    id: str
    source_insight_id: str
    action_type: str = Field(
        ...,
        description="Type: marketing_campaign, listing_improvement, product_opportunity, sourcing_brief, information_enrichment",
    )
    title: str
    objective: str
    evidence: List[str]
    recommended_action: str
    relevant_products: List[str] = Field(default_factory=list)
    content_payload: Dict[str, Any] = Field(default_factory=dict)
    seller_approval_required: bool = True
    is_approved: bool = False
    status: str = Field(default="Prepared for Tanu handoff")
    created_at: str


class ActionGenerateRequest(BaseModel):
    """Request to generate a Tanu-ready action brief from an insight."""

    insight_id: str
    action_type: Optional[str] = "product_opportunity"


class ActionUpdateRequest(BaseModel):
    """Request to edit or approve an action brief."""

    title: Optional[str] = None
    recommended_action: Optional[str] = None
    is_approved: Optional[bool] = None
    status: Optional[str] = None
