"""Unit tests for Gemini Query Planner."""

from decimal import Decimal
import pytest
from moolya.schemas.intent import ShoppingIntent
from moolya.services.query_planner import GeminiQueryPlanner


@pytest.fixture
def query_planner():
    return GeminiQueryPlanner()


def test_query_planner_generates_variants_within_budget(query_planner):
    """Verify search variants do not exceed user budget and construct proper variants."""
    intent = ShoppingIntent(
        category="smartphone",
        budget_max=Decimal("25000.00"),
        currency="INR",
        priorities={"camera": 0.40, "battery": 0.35, "performance": 0.25},
        hard_constraints=["budget_max"],
        search_query="smartphone under 25000",
        language="hinglish",
    )

    plan = query_planner.plan_queries("25k ke andar camera aur battery phone", intent=intent)

    assert plan.original_language == "hinglish"
    assert len(plan.search_variants) >= 3

    # Guardrails:
    # 1. Budget is preserved in variants
    for variant in plan.search_variants:
        assert "25000" in variant, f"Budget missing in variant: {variant}"

    # 2. Hard filters contain max_price = 25000
    assert plan.hard_filters["max_price"] == Decimal("25000.00")

    # 3. No unmentioned brands were invented
    assert "brand" not in plan.hard_filters


def test_query_planner_does_not_invent_brand(query_planner):
    """Verify planner does not hallucinate brand preferences."""
    intent = ShoppingIntent(
        category="laptop",
        budget_max=Decimal("60000.00"),
        search_query="laptop under 60000",
        language="en-IN",
    )

    plan = query_planner.plan_queries("gaming laptop under 60k", intent=intent)
    assert len(plan.intent.brand_preferences) == 0
    assert "brand" not in plan.hard_filters
