"""Search orchestration service across providers."""

import uuid
from typing import Optional
from moolya.core.logging import logger
from moolya.integrations.gemini.client import intent_client
from moolya.integrations.providers.registry import provider_registry
from moolya.schemas.search import SearchRequest, SearchResponse


class SearchService:
    """Coordinates search across providers with intent guidance."""

    @staticmethod
    async def execute_search(request: SearchRequest) -> SearchResponse:
        """Search products across registered providers."""
        search_id = f"search_{uuid.uuid4().hex[:12]}"
        logger.info(f"Executing search ID={search_id} query='{request.query}'")

        # 1. Parse intent
        intent, _, _ = intent_client.extract_intent(query=request.query)

        # 2. Build provider filters
        filters = {}
        if request.category:
            filters["category"] = request.category
        elif intent.category and intent.category != "general":
            filters["category"] = intent.category

        if request.brand:
            filters["brand"] = request.brand
        elif intent.brand_preferences:
            filters["brand"] = intent.brand_preferences[0]

        if request.max_price is not None:
            filters["max_price"] = request.max_price
        elif intent.budget_max is not None:
            filters["max_price"] = intent.budget_max

        if request.min_price is not None:
            filters["min_price"] = request.min_price
        elif intent.budget_min is not None:
            filters["min_price"] = intent.budget_min

        # 3. Query all providers concurrently
        offers, contacted, failed = await provider_registry.search_all(
            query=intent.search_query or request.query,
            filters=filters,
        )

        return SearchResponse(
            search_id=search_id,
            session_id=request.session_id,
            query=request.query,
            intent=intent,
            results=offers,
            total_found=len(offers),
            providers_contacted=contacted,
            providers_failed=failed,
        )


search_service = SearchService()
