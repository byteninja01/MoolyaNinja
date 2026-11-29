"""Comparison orchestration service."""

import uuid
from typing import List, Optional
from moolya.core.logging import logger
from moolya.integrations.gemini.client import intent_client
from moolya.integrations.providers.demo import DEMO_OFFERS_CATALOG
from moolya.integrations.providers.registry import provider_registry
from moolya.schemas.comparison import ComparisonRequest, ComparisonResponse, RankedProduct
from moolya.schemas.intent import ShoppingIntent
from moolya.schemas.product import NormalizedProductOffer
from moolya.services.entity_resolver import entity_resolver
from moolya.services.ranking_engine import ranking_engine


class ComparisonService:
    """Orchestrates normalization, entity resolution, pricing, and preference ranking."""

    @staticmethod
    async def compare_products(request: ComparisonRequest) -> ComparisonResponse:
        """Execute end-to-end product comparison and ranking."""
        search_id = request.search_id or f"cmp_{uuid.uuid4().hex[:12]}"

        # 1. Resolve or extract intent
        if request.intent:
            intent = request.intent
        elif request.query:
            intent, _, _ = intent_client.extract_intent(query=request.query)
        else:
            # Default empty intent
            intent = ShoppingIntent(
                category="general",
                search_query="",
                currency="INR",
            )

        # 2. Gather candidate offers
        candidate_offers: List[NormalizedProductOffer] = []
        if request.product_offers:
            candidate_offers = request.product_offers
        else:
            # Query registered providers
            filters = {}
            if intent.category and intent.category != "general":
                filters["category"] = intent.category
            if intent.budget_max:
                filters["max_price"] = intent.budget_max

            offers, _, _ = await provider_registry.search_all(
                query=intent.search_query or (request.query or ""),
                filters=filters,
            )
            candidate_offers = offers

            # Fallback if no offers matched filters
            if not candidate_offers:
                raw_offers = [NormalizedProductOffer(**d) for d in DEMO_OFFERS_CATALOG]
                candidate_offers = raw_offers

        total_candidates = len(candidate_offers)

        # 3. Entity Resolution (grouping identical SKUs, separating variants)
        resolved_entities = entity_resolver.resolve(candidate_offers)

        # 4. Preference Ranking (hard constraints filter + soft preference scoring)
        ranked_products, filtered_out = ranking_engine.rank_entities(
            entities=resolved_entities,
            intent=intent,
        )

        # 5. Synthesize Actionable Insights
        insights = []
        if ranked_products:
            top_pick = ranked_products[0]
            insights.append(
                f"Top recommendation: {top_pick.brand} {top_pick.model} at effective price {top_pick.best_offer.price_breakdown.effective_price} {top_pick.best_offer.price_breakdown.currency}."
            )
            # Check for multiple merchant options
            if len(top_pick.all_merchant_offers) > 1:
                cheapest = min(top_pick.all_merchant_offers, key=lambda o: o.price_breakdown.effective_price)
                insights.append(
                    f"Merchant comparison: {cheapest.provider} offers the best price at {cheapest.price_breakdown.effective_price} INR."
                )
            if filtered_out > 0:
                insights.append(
                    f"{filtered_out} product options were filtered out due to budget or specification constraints."
                )

        return ComparisonResponse(
            search_id=search_id,
            intent=intent,
            ranked_products=ranked_products,
            filtered_out_count=filtered_out,
            total_candidates=total_candidates,
            insights=insights,
        )


comparison_service = ComparisonService()
