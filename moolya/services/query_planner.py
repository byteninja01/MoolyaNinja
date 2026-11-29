"""Gemini Query Planner service.

Translates natural language shopper intent into provider-specific query variations,
category keywords, hard filters, and preferred attributes.

Strict Guardrails:
- Never expands beyond customer's stated budget.
- Never invents brand preferences not present in original input.
"""

from typing import Any, Dict, List, Optional
from moolya.core.logging import logger
from moolya.integrations.gemini.client import GeminiIntentClient, intent_client
from moolya.schemas.intent import ShoppingIntent
from moolya.schemas.query_plan import QueryPlan


class GeminiQueryPlanner:
    """Plans multi-provider marketplace discovery queries using Gemini or deterministic heuristics."""

    def __init__(self, client: Optional[GeminiIntentClient] = None):
        self.client = client or intent_client

    def plan_queries(self, query: str, intent: Optional[ShoppingIntent] = None) -> QueryPlan:
        """Generate category-specific search variants and hard filters from intent."""
        if not intent:
            intent, _, _ = self.client.extract_intent(query)

        # 1. Base category terms
        cat_terms = [intent.category]
        if intent.product_type and intent.product_type != intent.category:
            cat_terms.append(intent.product_type)

        # 2. Hard filters (strict boundary checks)
        hard_filters: Dict[str, Any] = {}
        if intent.budget_max is not None:
            hard_filters["max_price"] = intent.budget_max
        if intent.budget_min is not None:
            hard_filters["min_price"] = intent.budget_min
        if intent.category and intent.category != "general":
            hard_filters["category"] = intent.category

        # Guardrail: Only include brand in hard filters if customer explicitly specified it
        if intent.brand_preferences and "brand" in intent.hard_constraints:
            hard_filters["brand"] = intent.brand_preferences[0]

        # 3. Generate Search Variants without altering intent or exceeding budget
        budget_str = f"under {int(intent.budget_max)}" if intent.budget_max else ""
        brand_prefix = f"{intent.brand_preferences[0]} " if intent.brand_preferences else ""
        cat_name = intent.product_type or intent.category or "product"

        variants: List[str] = []

        # Variant 1: Canonical query (e.g. "Smartphone under INR 25000")
        v1 = f"{brand_prefix}{cat_name} {budget_str}".strip()
        variants.append(v1)

        # Variant 2 & 3: Priority-focused variants if user specified priorities
        for p_name in intent.priorities.keys():
            if "camera" in p_name:
                v_cam = f"Best camera {brand_prefix}{cat_name} {budget_str}".strip()
                if v_cam not in variants:
                    variants.append(v_cam)
            elif "battery" in p_name:
                v_bat = f"{brand_prefix}{cat_name} with large battery {budget_str}".strip()
                if v_bat not in variants:
                    variants.append(v_bat)
            elif "performance" in p_name or "gaming" in p_name:
                v_game = f"Gaming {brand_prefix}{cat_name} {budget_str}".strip()
                if v_game not in variants:
                    variants.append(v_game)

        # Provider-specific queries
        provider_queries = {
            "serpapi": variants[0],
            "amazon": f"{brand_prefix}{cat_name} {' '.join(intent.priorities.keys())}".strip(),
            "flipkart": variants[0],
            "demo_marketplace": variants[0],
        }

        return QueryPlan(
            original_language=intent.language,
            intent=intent,
            category_keywords=cat_terms,
            search_variants=variants,
            hard_filters=hard_filters,
            preferred_attributes=dict(intent.priorities),
            provider_specific_queries=provider_queries,
        )


query_planner = GeminiQueryPlanner()
