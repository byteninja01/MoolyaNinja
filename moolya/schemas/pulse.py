"""Schemas for Moolya Pulse demand intelligence and Demand Radar."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PulseOverviewResponse(BaseModel):
    """Aggregate demand intelligence overview."""

    total_requests: int
    unmatched_requests: int
    top_categories: List[Dict[str, Any]]
    common_missing_attributes: List[Dict[str, Any]]
    budget_distribution: List[Dict[str, Any]]
    top_product_opportunities: List[Dict[str, Any]]
    explicit_purchase_objections: List[Dict[str, Any]]
    search_trends: List[Dict[str, Any]]
    data_context: str = Field(
        default="aggregated_moolya_shopping_intent",
        description="'aggregated_moolya_shopping_intent' or 'connected_seller_storefront'",
    )
    is_demo_dataset: bool = Field(
        default=True,
        description="Must be labeled 'Illustrative demo dataset' when demo records are displayed.",
    )
    connected_storefront: Optional[Dict[str, Any]] = None


class DemandRadarInsight(BaseModel):
    """Specific clustered demand requirement identified by Demand Radar."""

    id: str
    title: str
    category: str
    budget_preference: str
    anonymized_requests_count: int
    time_period: str
    common_preferences: List[str]
    unmet_reason: str
    supporting_evidence: List[str]
    suggested_action: str
    aggregation_threshold_met: bool = True


class DemandRadarListResponse(BaseModel):
    """List of aggregated Demand Radar insights."""

    insights: List[DemandRadarInsight]
    min_aggregation_threshold: int = 5
    total_eligible_signals: int
    is_demo_dataset: bool = True
