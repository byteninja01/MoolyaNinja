"""Unit tests for Phase 2 marketplace discovery providers and resilience."""

import json
from decimal import Decimal
from pathlib import Path
import pytest

from moolya.integrations.providers.amazon import AmazonProvider
from moolya.integrations.providers.base import ProductSearchProvider
from moolya.integrations.providers.flipkart import FlipkartProvider
from moolya.integrations.providers.manager import ProviderManager
from moolya.integrations.providers.meesho import MeeshoProvider
from moolya.integrations.providers.serpapi import SerpApiProvider
from moolya.schemas.intent import ShoppingIntent
from moolya.services.entity_resolver import EntityResolver
from moolya.services.ranking_engine import PreferenceRankingEngine

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def serpapi_fixture():
    with open(FIXTURES_DIR / "serpapi_shopping_fixture.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def amazon_fixture():
    with open(FIXTURES_DIR / "amazon_creators_fixture.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def flipkart_fixture():
    with open(FIXTURES_DIR / "flipkart_affiliate_fixture.json", encoding="utf-8") as f:
        return json.load(f)


def test_serpapi_fixture_parsing(serpapi_fixture):
    """Verify parsing of realistic Google Shopping SerpApi response."""
    provider = SerpApiProvider()
    results = provider.parse_shopping_results(serpapi_fixture)

    assert len(results) == 3

    # Check first item: OnePlus Nord CE 4
    op = results[0]
    assert op.title == "OnePlus Nord CE 4 5G (Dark Chrome, 8GB RAM, 128GB Storage)"
    assert op.brand == "OnePlus"
    assert op.price == Decimal("24999.00")
    assert op.currency == "INR"
    assert op.rating == 4.4
    assert op.review_count == 3420
    assert op.shipping_cost == Decimal("0.00")  # 'Free delivery' mapped to 0.00
    assert op.product_url.startswith("https://")
    assert op.data_source == "serpapi_google_shopping"
    assert op.variant_attributes.get("ram") == "8GB"

    # Check second item: Samsung Galaxy M35 with 99 delivery
    sam = results[1]
    assert sam.brand == "Samsung"
    assert sam.price == Decimal("21499.00")
    assert sam.shipping_cost == Decimal("99.00")  # '₹99 delivery' extracted accurately

    # Check third item: delivery missing (must not assume zero!)
    moto = results[2]
    assert moto.shipping_cost is None


def test_serpapi_parses_only_explicit_card_discount_text(serpapi_fixture):
    """Keep card offers grounded in explicit retailer listing text."""
    serpapi_fixture["shopping_results"][0]["extensions"] = [
        "10% instant discount with IDFC FIRST Bank Credit Card"
    ]
    serpapi_fixture["shopping_results"][1]["extensions"] = [
        "Credit card available"
    ]

    results = SerpApiProvider().parse_shopping_results(serpapi_fixture)

    assert results[0].card_offer_text == (
        "10% instant discount with IDFC FIRST Bank Credit Card"
    )
    assert results[1].card_offer_text is None
    assert results[2].card_offer_text is None


@pytest.mark.asyncio
async def test_serpapi_category_filter_reaches_ranker(monkeypatch, serpapi_fixture):
    """Keep Google Shopping results rankable under the requested product category."""
    serpapi_fixture["shopping_results"][0]["extensions"] = [
        "₹2,000 off with IDFC FIRST Bank Credit Card"
    ]

    class FakeResponse:
        status_code = 200

        def raise_for_status(self):
            pass

        def json(self):
            return serpapi_fixture

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

        async def get(self, *args, **kwargs):
            return FakeResponse()

    monkeypatch.setattr(
        "moolya.integrations.providers.serpapi.httpx.AsyncClient",
        FakeAsyncClient,
    )
    provider = SerpApiProvider(api_key="test-serpapi-key")
    offers = await provider.search_products(
        "smartphone under 25000",
        filters={"category": "smartphone"},
    )

    entities = EntityResolver.resolve(offers)
    intent = ShoppingIntent(
        category="smartphone",
        budget_max=Decimal("25000"),
        search_query="smartphone under 25000",
    )
    ranked, filtered_count = PreferenceRankingEngine.rank_entities(entities, intent)

    assert len(offers) == 3
    assert all(offer.category == "smartphone" for offer in offers)
    assert len(ranked) == 3
    assert filtered_count == 0
    oneplus = next(product for product in ranked if product.brand == "OnePlus")
    assert oneplus.best_offer.card_offer_text == (
        "₹2,000 off with IDFC FIRST Bank Credit Card"
    )


def test_amazon_fixture_parsing(amazon_fixture):
    """Verify parsing of Amazon Creators API response."""
    provider = AmazonProvider(partner_tag="moolya-test-21")
    results = provider.parse_amazon_results(amazon_fixture)

    assert len(results) == 2

    asin1 = results[0]
    assert asin1.provider_product_id == "B0CZDLT2S3"
    assert asin1.brand == "OnePlus"
    assert asin1.price == Decimal("24999.00")
    assert asin1.shipping_cost == Decimal("0.00")
    assert asin1.rating == 4.4
    assert asin1.review_count == 3420
    assert "tag=moolya-test-21" in asin1.affiliate_url


def test_flipkart_fixture_parsing(flipkart_fixture):
    """Verify parsing of Flipkart Affiliate API response."""
    provider = FlipkartProvider(affiliate_id="test_affiliate", affiliate_token="test_token")
    results = provider.parse_flipkart_results(flipkart_fixture)

    assert len(results) == 2

    item1 = results[0]
    assert item1.provider_product_id == "MOBGZ7Z2F5G6G7G8"
    assert item1.brand == "Samsung"
    assert item1.price == Decimal("21499.00")
    assert item1.original_price == Decimal("24499.00")
    assert item1.availability == "in_stock"
    assert item1.data_source == "flipkart_affiliate_api"


def test_meesho_provider_policy():
    """Verify Meesho provider follows strict no-scraping policy and reports honest status."""
    meesho = MeeshoProvider(enabled=False)
    assert meesho.is_connected() is False

    import asyncio
    status = asyncio.run(meesho.get_provider_status())
    assert status["status"] == "disabled"
    assert status["connected"] is False
    assert "Scraping is prohibited" in status["reason"]


def test_missing_credentials_status():
    """Verify unconfigured providers report unavailable status honestly."""
    import asyncio

    serpapi = SerpApiProvider(api_key="")
    assert serpapi.is_connected() is False
    status = asyncio.run(serpapi.get_provider_status())
    assert status["status"] == "unavailable"
    assert status["connected"] is False

    amazon = AmazonProvider(client_id="", client_secret="", partner_tag="")
    assert amazon.is_connected() is False
    amz_status = asyncio.run(amazon.get_provider_status())
    assert amz_status["status"] == "unavailable"


@pytest.mark.asyncio
async def test_provider_manager_demo_mode_fallback(monkeypatch):
    """Verify ProviderManager gracefully falls back to Demo Mode when live providers are not configured."""
    monkeypatch.setattr("moolya.core.config.settings.SERPAPI_API_KEY", "")
    manager = ProviderManager()
    # No live keys configured in test environment
    results, contacted, failed, is_demo_mode = await manager.search_all("phone under 25000")

    assert is_demo_mode is True
    assert "demo_marketplace" in contacted
    assert len(results) > 0
    assert all(r.data_source == "demo_catalog" for r in results)


@pytest.mark.asyncio
async def test_provider_manager_timeout_resilience():
    """Verify ProviderManager enforces provider timeouts without failing other providers."""
    import asyncio

    class SlowMockProvider(ProductSearchProvider):
        @property
        def provider_id(self) -> str:
            return "slow_provider"

        @property
        def display_name(self) -> str:
            return "Slow Provider"

        def is_connected(self) -> bool:
            return True

        async def get_provider_status(self):
            return {"status": "operational", "connected": True}

        async def search_products(self, query, filters=None):
            await asyncio.sleep(0.5)  # Exceeds provider timeout
            return []

        async def get_product_details(self, pid):
            return None

    manager = ProviderManager()
    manager.register(SlowMockProvider())

    # ProviderManager should handle timeout and not crash
    with pytest.raises(TimeoutError):
        await manager._execute_with_retry(SlowMockProvider(), "test", timeout_override=0.05)
