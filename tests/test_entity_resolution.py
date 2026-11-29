"""Unit tests for entity resolution, exact matching, and strict variant separation."""

from decimal import Decimal
from moolya.schemas.product import NormalizedProductOffer
from moolya.services.entity_resolver import EntityResolver


def test_exact_gtin_matching():
    """Verify two offers with identical GTIN match regardless of slight title variance."""
    o1 = NormalizedProductOffer(
        provider="provider_a",
        provider_product_id="P1",
        title="OnePlus Nord CE 4 5G 8GB/128GB Dark Chrome",
        brand="OnePlus",
        model="Nord CE 4 5G",
        category="smartphone",
        variant_attributes={"ram": "8GB", "storage": "128GB"},
        price=Decimal("24999.00"),
        gtin="8901234567890",
        product_url="https://a.com/p1",
    )
    o2 = NormalizedProductOffer(
        provider="provider_b",
        provider_product_id="P2",
        title="OnePlus Nord CE4 (8GB RAM, 128GB Storage)",
        brand="OnePlus",
        model="Nord CE 4 5G",
        category="smartphone",
        variant_attributes={"ram": "8GB", "storage": "128GB"},
        price=Decimal("24499.00"),
        gtin="8901234567890",
        product_url="https://b.com/p2",
    )

    assert EntityResolver.offers_match_exactly(o1, o2) is True


def test_variant_separation_never_merges():
    """CRITICAL REQUIREMENT: Incompatible variants (e.g. 8GB vs 12GB RAM, 128GB vs 256GB storage)

    MUST NEVER BE MERGED into the same entity!
    """
    o128 = NormalizedProductOffer(
        provider="provider_a",
        provider_product_id="OP-128",
        title="OnePlus Nord CE 4 5G (8GB RAM, 128GB Storage)",
        brand="OnePlus",
        model="Nord CE 4 5G",
        category="smartphone",
        variant_attributes={"ram": "8GB", "storage": "128GB"},
        price=Decimal("24999.00"),
        gtin="8901234567890",
        product_url="https://a.com/p1",
    )
    o256 = NormalizedProductOffer(
        provider="provider_a",
        provider_product_id="OP-256",
        title="OnePlus Nord CE 4 5G (8GB RAM, 256GB Storage)",
        brand="OnePlus",
        model="Nord CE 4 5G",
        category="smartphone",
        variant_attributes={"ram": "8GB", "storage": "256GB"},
        price=Decimal("26999.00"),
        gtin="8901234567891",
        product_url="https://a.com/p2",
    )

    # Must NOT match
    assert EntityResolver.offers_match_exactly(o128, o256) is False

    # Resolution must keep them as 2 separate entities
    entities = EntityResolver.resolve([o128, o256])
    assert len(entities) == 2
    assert entities[0].entity_id != entities[1].entity_id


def test_entity_resolution_clusters_identical_offers():
    """Verify offers for exact same model from different stores are clustered into one entity."""
    o1 = NormalizedProductOffer(
        provider="store_one",
        provider_product_id="S1",
        title="Samsung Galaxy M35 5G (8GB RAM, 128GB)",
        brand="Samsung",
        model="Galaxy M35 5G",
        category="smartphone",
        variant_attributes={"ram": "8GB", "storage": "128GB"},
        price=Decimal("21499.00"),
        product_url="https://s1.com/p",
    )
    o2 = NormalizedProductOffer(
        provider="store_two",
        provider_product_id="S2",
        title="Samsung Galaxy M35 5G - Moonlight Blue, 8GB/128GB",
        brand="Samsung",
        model="Galaxy M35 5G",
        category="smartphone",
        variant_attributes={"ram": "8GB", "storage": "128GB"},
        price=Decimal("21299.00"),
        product_url="https://s2.com/p",
    )

    entities = EntityResolver.resolve([o1, o2])
    assert len(entities) == 1
    assert len(entities[0].offers) == 2
