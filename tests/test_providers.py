"""Unit tests for product search provider and failure resilience."""

import pytest
from moolya.integrations.providers.base import ProductSearchProvider
from moolya.integrations.providers.demo import DemoMarketplaceProvider
from moolya.integrations.providers.registry import ProviderRegistry
from moolya.schemas.product import NormalizedProductOffer


class FailingMockProvider(ProductSearchProvider):
    """Mock provider that simulates an API timeout / outage."""

    @property
    def provider_id(self) -> str:
        return "failing_provider"

    @property
    def display_name(self) -> str:
        return "Failing Mock Provider"

    async def search_products(self, query: str, filters=None):
        raise ConnectionError("Upstream retailer gateway timeout 504")

    async def get_product_details(self, product_id: str):
        raise ConnectionError("Upstream timeout")

    async def get_provider_status(self):
        raise ConnectionError("Down")


@pytest.mark.asyncio
async def test_demo_marketplace_provider():
    """Verify demo provider retrieves labeled sample data."""
    provider = DemoMarketplaceProvider()
    status = await provider.get_provider_status()

    assert status["healthy"] is True
    assert status["is_demo"] is True
    assert status["total_sample_offers"] >= 15

    results = await provider.search_products("OnePlus Nord")
    assert len(results) > 0
    assert any("OnePlus" in r.title for r in results)


@pytest.mark.asyncio
async def test_provider_registry_handles_failure_gracefully():
    """CRITICAL REQUIREMENT: Provider failure handling.

    If one provider fails, healthy providers still deliver results and failed provider is recorded.
    """
    registry = ProviderRegistry()
    registry.register(DemoMarketplaceProvider())
    registry.register(FailingMockProvider())

    offers, contacted, failed = await registry.search_all("smartphone")

    assert "demo_marketplace" in contacted
    assert "failing_provider" in contacted
    assert "failing_provider" in failed
    # Should still succeed in returning offers from healthy provider
    assert len(offers) > 0
