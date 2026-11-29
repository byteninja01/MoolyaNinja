"""Database repository for persisting sessions, searches, and recommendations."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


def utc_now() -> datetime:
    return datetime.now(timezone.utc)

from moolya.db.models import (
    ActionBrief,
    DemandSignal,
    InteractionMetadata,
    OutboundClick,
    ProductIdentifier,
    RecommendationRecord,
    SearchRequest,
    ShoppingSession,
)
from moolya.schemas.comparison import RankedProduct
from moolya.schemas.intent import ShoppingIntent


class MoolyaRepository:
    """Repository handling all database persistence operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_session(
        self,
        session_id: Optional[str] = None,
        language: str = "en-IN",
        currency: str = "INR",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ShoppingSession:
        """Fetch existing session or create a new one."""
        if session_id:
            stmt = select(ShoppingSession).where(ShoppingSession.id == session_id)
            result = await self.session.execute(stmt)
            existing = result.scalar_one_or_none()
            if existing:
                existing.last_active_at = utc_now()
                await self.session.commit()
                return existing

        new_session = ShoppingSession(
            id=session_id,
            preferred_language=language,
            preferred_currency=currency,
            client_metadata=metadata or {},
        )
        self.session.add(new_session)
        await self.session.commit()
        await self.session.refresh(new_session)
        return new_session

    async def record_search(
        self,
        search_id: str,
        raw_query: str,
        intent: ShoppingIntent,
        session_id: Optional[str] = None,
    ) -> SearchRequest:
        """Record a customer search query and structured intent."""
        search_rec = SearchRequest(
            id=search_id,
            session_id=session_id,
            raw_query=raw_query,
            normalized_query=intent.search_query,
            detected_category=intent.category,
            extracted_intent=intent.model_dump(mode="json"),
        )
        self.session.add(search_rec)

        # Also register demand signal
        if intent.category and intent.category != "general":
            demand_sig = DemandSignal(
                category=intent.category,
                budget_max=intent.budget_max,
                requested_features=list(intent.priorities.keys()) + intent.soft_preferences,
                language=intent.language,
            )
            self.session.add(demand_sig)

        await self.session.commit()
        await self.session.refresh(search_rec)
        return search_rec

    async def get_search(self, search_id: str) -> Optional[SearchRequest]:
        """Fetch search request by ID."""
        stmt = select(SearchRequest).where(SearchRequest.id == search_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def record_recommendations(
        self,
        search_id: str,
        ranked_products: List[RankedProduct],
    ) -> List[RecommendationRecord]:
        """Record the top recommendations generated for a search."""
        records = []
        for idx, item in enumerate(ranked_products, start=1):
            rec = RecommendationRecord(
                search_id=search_id,
                entity_id=item.entity_id,
                rank_position=idx,
                overall_score=item.overall_score,
                effective_price=item.best_offer.price_breakdown.effective_price,
                merchant_provider=item.best_offer.provider,
                match_reasons=item.match_reasons,
            )
            self.session.add(rec)
            records.append(rec)

        await self.session.commit()
        return records

    async def get_recommendations_for_search(
        self,
        search_id: str,
    ) -> List[RecommendationRecord]:
        """Fetch stored recommendations for a search ID."""
        stmt = (
            select(RecommendationRecord)
            .where(RecommendationRecord.search_id == search_id)
            .order_by(RecommendationRecord.rank_position)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def record_interaction(
        self,
        interaction_type: str,
        latency_ms: Optional[float] = None,
        session_id: Optional[str] = None,
        search_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> InteractionMetadata:
        """Audit interaction and telemetry."""
        meta = InteractionMetadata(
            session_id=session_id,
            search_id=search_id,
            interaction_type=interaction_type,
            latency_ms=latency_ms,
            details=details or {},
        )
        self.session.add(meta)
        await self.session.commit()
        return meta

    async def record_outbound_click(
        self,
        entity_id: str,
        provider: str,
        provider_product_id: str,
        redirect_url: str,
        session_id: Optional[str] = None,
        search_id: Optional[str] = None,
    ) -> OutboundClick:
        """Log customer click-out to external merchant."""
        click = OutboundClick(
            session_id=session_id,
            search_id=search_id,
            entity_id=entity_id,
            provider=provider,
            provider_product_id=provider_product_id,
            redirect_url=redirect_url,
        )
        self.session.add(click)
        await self.session.commit()
        return click
