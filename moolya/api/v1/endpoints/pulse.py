"""Endpoints for Moolya Pulse demand analytics and Demand Radar."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from moolya.db.session import get_db_session
from moolya.schemas.pulse import DemandRadarInsight, DemandRadarListResponse, PulseOverviewResponse
from moolya.services.pulse_service import pulse_service

router = APIRouter(prefix="/pulse", tags=["Moolya Pulse Intelligence"])


@router.get("/overview", response_model=PulseOverviewResponse)
async def get_pulse_overview(
    time_period: str = Query(default="30d", description="Time window ('7d', '30d', '90d')."),
    context: str = Query(
        default="aggregated_moolya_shopping_intent",
        description="Data context: 'aggregated_moolya_shopping_intent' or 'connected_seller_storefront'.",
    ),
    db: AsyncSession = Depends(get_db_session),
) -> PulseOverviewResponse:
    """Retrieve aggregate consumer shopping intent metrics and market opportunity signals."""
    return await pulse_service.get_overview(
        session=db,
        time_period=time_period,
        context=context,
    )


@router.get("/insights", response_model=DemandRadarListResponse)
async def get_demand_radar_insights(
    min_threshold: int = Query(default=5, ge=1, description="Minimum aggregation threshold count."),
) -> DemandRadarListResponse:
    """Retrieve high-confidence Demand Radar insight clusters exceeding threshold."""
    return pulse_service.get_radar_insights(min_threshold=min_threshold)


@router.get("/insights/{insight_id}", response_model=DemandRadarInsight)
async def get_demand_radar_insight_detail(insight_id: str) -> DemandRadarInsight:
    """Retrieve detailed demand intelligence for a specific Demand Radar insight."""
    insight = pulse_service.get_insight_by_id(insight_id)
    if not insight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Demand Radar insight '{insight_id}' not found.",
        )
    return insight
