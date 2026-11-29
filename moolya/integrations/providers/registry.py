"""Provider registry for managing and querying active product search providers."""

import asyncio
from typing import Any, Dict, List, Optional
from moolya.core.logging import logger
from moolya.integrations.providers.base import ProductSearchProvider
from moolya.integrations.providers.demo import DemoMarketplaceProvider
from moolya.schemas.product import NormalizedProductOffer


class ProviderRegistry:
    """Registry maintaining active e-commerce providers."""

    def __init__(self):
        self._providers: Dict[str, ProductSearchProvider] = {}
        # Automatically register demo provider
        self.register(DemoMarketplaceProvider())

    def register(self, provider: ProductSearchProvider) -> None:
        """Register a provider instance."""
        self._providers[provider.provider_id] = provider
        logger.info(f"Registered provider: {provider.provider_id} ({provider.display_name})")

    def unregister(self, provider_id: str) -> None:
        """Unregister a provider."""
        if provider_id in self._providers:
            del self._providers[provider_id]

    def get(self, provider_id: str) -> Optional[ProductSearchProvider]:
        """Retrieve provider by ID."""
        return self._providers.get(provider_id)

    def list_providers(self) -> List[ProductSearchProvider]:
        """List all registered providers."""
        return list(self._providers.values())

    async def get_all_statuses(self) -> List[Dict[str, Any]]:
        """Get operational health status from all registered providers."""
        tasks = [provider.get_provider_status() for provider in self._providers.values()]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        statuses = []
        for provider, res in zip(self._providers.values(), results):
            if isinstance(res, Exception):
                statuses.append({
                    "provider_id": provider.provider_id,
                    "display_name": provider.display_name,
                    "status": "degraded",
                    "healthy": False,
                    "error": str(res),
                })
            else:
                statuses.append(res)
        return statuses

    async def search_all(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> tuple[List[NormalizedProductOffer], List[str], List[str]]:
        """Query all registered providers concurrently.

        Returns (combined_offers, providers_contacted, providers_failed).
        Ensures partial provider failures do not fail the overall search.
        """
        providers = list(self._providers.values())
        if not providers:
            return [], [], []

        tasks = [p.search_products(query, filters) for p in providers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        combined_offers: List[NormalizedProductOffer] = []
        contacted: List[str] = []
        failed: List[str] = []

        for provider, res in zip(providers, results):
            contacted.append(provider.provider_id)
            if isinstance(res, Exception):
                logger.error(f"Provider {provider.provider_id} query failed: {res}")
                failed.append(provider.provider_id)
            elif isinstance(res, list):
                combined_offers.extend(res)

        return combined_offers, contacted, failed


provider_registry = ProviderRegistry()
