"""Unit tests for preference ranking, hard-constraint filtering, and specification evidence."""

from decimal import Decimal
import pytest
from moolya.schemas.intent import ShoppingIntent
from moolya.schemas.product import NormalizedProductOffer
from moolya.services.entity_resolver import EntityResolver
from moolya.services.ranking_engine import PreferenceRankingEngine
from moolya.services.spec_evidence import SpecEvidenceService


def test_hard_constraint_budget_filtering(sample_phone_offers):
    """Verify products exceeding budget_max are strictly filtered out."""
    entities = EntityResolver.resolve(sample_phone_offers)

    # Intent with strict budget_max = 22000
    intent = ShoppingIntent(
        category="smartphone",
        budget_max=Decimal("22000.00"),
        hard_constraints=["budget_max"],
        search_query="phone under 22000",
    )

    ranked, filtered_count = PreferenceRankingEngine.rank_entities(entities, intent)

    # Only Samsung Galaxy M35 (at 21499) should survive; OnePlus models (24499 - 26999) must be filtered
    assert len(ranked) == 1
    assert ranked[0].brand == "Samsung"
    assert filtered_count > 0


def test_unknown_provider_category_does_not_reject_matching_search(sample_phone_offers):
    """Treat missing provider category metadata as unknown, not as a mismatch."""
    unclassified_offer = sample_phone_offers[0].model_copy(
        update={"category": "general"}
    )
    entities = EntityResolver.resolve([unclassified_offer])
    intent = ShoppingIntent(
        category="smartphone",
        budget_max=Decimal("30000"),
        search_query="smartphone under 30000",
    )

    ranked, filtered_count = PreferenceRankingEngine.rank_entities(entities, intent)

    assert len(ranked) == 1
    assert filtered_count == 0


def test_known_category_mismatch_is_still_filtered(sample_phone_offers):
    """Do not weaken category filtering when a provider supplies a known category."""
    laptop_offer = sample_phone_offers[0].model_copy(update={"category": "laptop"})
    entities = EntityResolver.resolve([laptop_offer])
    intent = ShoppingIntent(
        category="smartphone",
        budget_max=Decimal("30000"),
        search_query="smartphone under 30000",
    )

    ranked, filtered_count = PreferenceRankingEngine.rank_entities(entities, intent)

    assert ranked == []
    assert filtered_count == 1


def test_soft_preference_scoring_and_priorities(sample_phone_offers):
    """Verify priority weights score products accurately."""
    entities = EntityResolver.resolve(sample_phone_offers)

    # User prioritizes battery (0.6) and camera (0.4) with budget 30000
    intent = ShoppingIntent(
        category="smartphone",
        budget_max=Decimal("30000.00"),
        hard_constraints=["budget_max"],
        priorities={"battery": 0.60, "camera": 0.40},
        search_query="phone with big battery and good camera",
    )

    ranked, _ = PreferenceRankingEngine.rank_entities(entities, intent)

    assert len(ranked) >= 2
    # Check that scores and match reasons were generated
    for p in ranked:
        assert p.overall_score > 0
        assert len(p.match_reasons) > 0
        assert "battery" in p.priority_scores
        assert "camera" in p.priority_scores


def test_spec_evidence_audit_unknowns():
    """Verify missing specs are marked as unknown and not hallucinated."""
    offer = NormalizedProductOffer(
        provider="demo_marketplace",
        provider_product_id="TEST-1",
        title="Generic Phone",
        brand="Generic",
        model="X1",
        category="smartphone",
        price=Decimal("10000.00"),
        product_url="https://example.com",
        attribute_evidence={
            "battery": {"value": "5000mAh", "source": "official_spec_sheet"},
        },
    )

    verified, missing = SpecEvidenceService.audit_offer_specs(
        offer,
        required_specs=["battery", "processor", "camera"],
    )

    assert "battery" in verified
    assert verified["battery"]["value"] == "5000mAh"
    assert "processor" in missing
    assert "camera" in missing


def test_exact_merchant_comparisons_kept_separate(sample_phone_offers):
    """Verify exact-product merchant offers are grouped in all_merchant_offers."""
    entities = EntityResolver.resolve(sample_phone_offers)
    intent = ShoppingIntent(
        category="smartphone",
        budget_max=Decimal("30000.00"),
        search_query="oneplus nord",
    )

    ranked, _ = PreferenceRankingEngine.rank_entities(entities, intent)

    oneplus_entity = next(r for r in ranked if r.brand == "OnePlus" and "128gb" in str(r.variant_attributes).lower())
    # Should contain both demo_marketplace and partner_store offers
    assert len(oneplus_entity.all_merchant_offers) == 2
    providers = {o.provider for o in oneplus_entity.all_merchant_offers}
    assert "demo_marketplace" in providers
    assert "partner_store" in providers
