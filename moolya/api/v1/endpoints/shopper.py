"""Shopper intelligence endpoints for intent, search, comparison, and feedback."""

import time
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from moolya.core.errors import ResourceNotFoundError, ValidationError
from moolya.core.logging import logger
from moolya.db.repository import MoolyaRepository
from moolya.db.session import get_db_session
from moolya.schemas.comparison import ComparisonRequest, ComparisonResponse
from moolya.schemas.feedback import FeedbackRequest, FeedbackResponse
from moolya.schemas.intent import IntentExtractionRequest, IntentExtractionResponse
from moolya.schemas.search import SearchRequest, SearchResponse
from moolya.schemas.turn import ShopperTurnRequest, ShopperTurnResponse
from moolya.services.comparison_service import comparison_service
from moolya.services.intent_service import intent_service
from moolya.services.safe_redirect import safe_redirect_service
from moolya.services.search_service import search_service
from moolya.services.shopper_turn_service import shopper_turn_service

router = APIRouter()


@router.post("/shopper/turn", response_model=ShopperTurnResponse, tags=["Shopper Intelligence"])
async def execute_shopper_turn(
    request: ShopperTurnRequest,
    db: AsyncSession = Depends(get_db_session),
) -> ShopperTurnResponse:
    """Execute complete unified shopper turn:

    Input -> Voice/Text -> Intent -> Query Plan -> Multi-Provider Search -> Normalization ->
    Entity Resolution -> Price Calculation -> Ranking -> Grounded Explanation -> (TTS) -> Safe Redirection.
    """
    start_time = time.perf_counter()
    response = await shopper_turn_service.process_turn(request)
    latency_ms = (time.perf_counter() - start_time) * 1000.0

    # Persist session, search, and recommendations
    try:
        repo = MoolyaRepository(db)
        await repo.get_or_create_session(
            session_id=response.session_id,
            language=request.language,
        )
        await repo.record_search(
            search_id=response.turn_id,
            raw_query=response.original_query,
            intent=response.intent,
            session_id=response.session_id,
        )
        if response.ranked_recommendations:
            await repo.record_recommendations(
                search_id=response.turn_id,
                ranked_products=response.ranked_recommendations,
            )
        await repo.record_interaction(
            interaction_type="shopper_turn",
            latency_ms=latency_ms,
            session_id=response.session_id,
            search_id=response.turn_id,
            details={
                "retrieved_count": response.total_offers_retrieved,
                "is_demo": response.is_demo_mode,
            },
        )
    except Exception as e:
        logger.warning(f"Failed to persist turn telemetry: {e}")

    return response


@router.get("/shopper/redirect", tags=["Shopper Intelligence"])
async def safe_merchant_redirect(
    url: str = Query(..., description="Destination merchant URL."),
    provider: Optional[str] = Query(default="merchant", description="Retailer provider identifier."),
    entity_id: Optional[str] = Query(default="", description="Product entity ID."),
    session_id: Optional[str] = Query(default=None, description="Active session ID."),
    search_id: Optional[str] = Query(default=None, description="Associated search turn ID."),
    db: AsyncSession = Depends(get_db_session),
) -> RedirectResponse:
    """Safe outbound merchant redirect with domain whitelisting to prevent open-redirect vulnerabilities."""
    try:
        validated_url = safe_redirect_service.validate_and_sanitize(url)
    except ValidationError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve),
        )

    # Record click attribution in database
    try:
        repo = MoolyaRepository(db)
        await repo.record_outbound_click(
            entity_id=entity_id or "unknown",
            provider=provider or "merchant",
            provider_product_id=entity_id or "unknown",
            redirect_url=validated_url,
            session_id=session_id,
            search_id=search_id,
        )
    except Exception as e:
        logger.warning(f"Failed to record outbound click: {e}")

    # Issue HTTP 307 Temporary Redirect
    return RedirectResponse(url=validated_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@router.post("/shopper/intent", response_model=IntentExtractionResponse, tags=["Shopper Intelligence"])
async def extract_shopper_intent(
    request: IntentExtractionRequest,
    db: AsyncSession = Depends(get_db_session),
) -> IntentExtractionResponse:
    """Extract structured ShoppingIntent from multilingual natural language queries (English, Hindi, Hinglish)."""
    start_time = time.perf_counter()
    response = await intent_service.extract_intent(request)
    latency_ms = (time.perf_counter() - start_time) * 1000.0

    # Record telemetry
    try:
        repo = MoolyaRepository(db)
        await repo.record_interaction(
            interaction_type="intent",
            latency_ms=latency_ms,
            session_id=request.session_id,
            details={"query": request.query, "category": response.intent.category},
        )
    except Exception as e:
        logger.warning(f"Could not persist interaction telemetry: {e}")

    return response


@router.post("/shopper/search", response_model=SearchResponse, tags=["Shopper Intelligence"])
async def search_shopper_products(
    request: SearchRequest,
    db: AsyncSession = Depends(get_db_session),
) -> SearchResponse:
    """Search products across registered providers guided by natural language intent."""
    start_time = time.perf_counter()
    response = await search_service.execute_search(request)
    latency_ms = (time.perf_counter() - start_time) * 1000.0

    # Persist search request and demand signal
    try:
        repo = MoolyaRepository(db)
        if response.intent:
            await repo.record_search(
                search_id=response.search_id,
                raw_query=request.query,
                intent=response.intent,
                session_id=request.session_id,
            )
        await repo.record_interaction(
            interaction_type="search",
            latency_ms=latency_ms,
            session_id=request.session_id,
            search_id=response.search_id,
            details={"results_count": response.total_found},
        )
    except Exception as e:
        logger.warning(f"Could not persist search record: {e}")

    return response


@router.get("/shopper/search/{search_id}", tags=["Shopper Intelligence"])
async def get_search_details(
    search_id: str,
    db: AsyncSession = Depends(get_db_session),
) -> Dict[str, Any]:
    """Retrieve previously executed search details and recorded intent."""
    repo = MoolyaRepository(db)
    search = await repo.get_search(search_id)
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Search request with ID '{search_id}' not found.",
        )

    return {
        "search_id": search.id,
        "session_id": search.session_id,
        "raw_query": search.raw_query,
        "normalized_query": search.normalized_query,
        "detected_category": search.detected_category,
        "extracted_intent": search.extracted_intent,
        "created_at": search.created_at.isoformat(),
    }


@router.post("/shopper/compare", response_model=ComparisonResponse, tags=["Shopper Intelligence"])
async def compare_shopper_products(
    request: ComparisonRequest,
    db: AsyncSession = Depends(get_db_session),
) -> ComparisonResponse:
    """Compare candidate products, separate variants, evaluate pricing, and rank against intent."""
    start_time = time.perf_counter()
    response = await comparison_service.compare_products(request)
    latency_ms = (time.perf_counter() - start_time) * 1000.0

    # Persist top recommendations into DB
    try:
        repo = MoolyaRepository(db)
        # Ensure search request row exists if not created prior
        existing_search = await repo.get_search(response.search_id)
        if not existing_search:
            await repo.record_search(
                search_id=response.search_id,
                raw_query=request.query or response.intent.search_query,
                intent=response.intent,
                session_id=request.search_id,
            )
        await repo.record_recommendations(
            search_id=response.search_id,
            ranked_products=response.ranked_products,
        )
        await repo.record_interaction(
            interaction_type="compare",
            latency_ms=latency_ms,
            search_id=response.search_id,
            details={"ranked_count": len(response.ranked_products)},
        )
    except Exception as e:
        logger.warning(f"Could not persist recommendation records: {e}")

    return response


@router.get("/shopper/recommendations/{search_id}", tags=["Shopper Intelligence"])
async def get_stored_recommendations(
    search_id: str,
    db: AsyncSession = Depends(get_db_session),
) -> Dict[str, Any]:
    """Retrieve saved recommendations for a given search_id."""
    repo = MoolyaRepository(db)
    recs = await repo.get_recommendations_for_search(search_id)
    if not recs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No recommendation records found for search_id '{search_id}'.",
        )

    return {
        "search_id": search_id,
        "total_recommendations": len(recs),
        "recommendations": [
            {
                "id": r.id,
                "entity_id": r.entity_id,
                "rank_position": r.rank_position,
                "overall_score": r.overall_score,
                "effective_price": float(r.effective_price),
                "merchant_provider": r.merchant_provider,
                "match_reasons": r.match_reasons,
                "created_at": r.created_at.isoformat(),
            }
            for r in recs
        ],
    }


@router.post("/shopper/feedback", response_model=FeedbackResponse, tags=["Shopper Intelligence"])
async def record_shopper_feedback(
    request: FeedbackRequest,
    db: AsyncSession = Depends(get_db_session),
) -> FeedbackResponse:
    """Record customer feedback, ratings, or outbound merchant clicks."""
    repo = MoolyaRepository(db)

    # Log interaction
    try:
        await repo.record_interaction(
            interaction_type="feedback",
            search_id=request.search_id,
            session_id=request.session_id,
            details={
                "feedback_type": request.feedback_type,
                "rating": request.rating,
                "product_entity_id": request.product_entity_id,
                "comments": request.comments,
            },
        )
    except Exception as e:
        logger.warning(f"Could not persist feedback: {e}")

    return FeedbackResponse(
        status="success",
        message="Thank you! Feedback recorded to improve shopping intelligence.",
    )
