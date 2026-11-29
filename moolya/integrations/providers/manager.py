"""Provider Manager orchestrating marketplace discovery providers.

Features:
- Maintains active provider registry (SerpApi, Amazon, Flipkart, Meesho, Demo).
- Executes concurrent searches using asyncio.
- Enforces strict provider-specific timeouts.
- Safely retries transient failures.
- Handles 429 rate limits and 5xx errors gracefully.
- Normalizes errors and returns partial results on single-provider failures.
- Falls back to clearly labeled Demo Mode when no live providers are configured.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional
import httpx

from moolya.core.config import settings
from moolya.core.logging import logger
from moolya.integrations.providers.amazon import AmazonProvider
from moolya.integrations.providers.base import ProductSearchProvider
from moolya.integrations.providers.demo import DemoMarketplaceProvider
from moolya.integrations.providers.flipkart import FlipkartProvider
from moolya.integrations.providers.meesho import MeeshoProvider
from moolya.integrations.providers.serpapi import SerpApiProvider
from moolya.schemas.product import NormalizedProductOffer


class ProviderManager:
    """Orchestrates marketplace providers with timeout enforcement, retries, and fallback."""

    def __init__(self):
        self._providers: Dict[str, ProductSearchProvider] = {}
        # Register core discovery providers
        self.register(SerpApiProvider())
        self.register(AmazonProvider())
        self.register(FlipkartProvider())
        self.register(MeeshoProvider())
        self.register(DemoMarketplaceProvider())

    def register(self, provider: ProductSearchProvider) -> None:
        """Register a provider instance."""
        self._providers[provider.provider_id] = provider
        logger.info(f"ProviderManager registered: {provider.provider_id} ({provider.display_name})")

    def unregister(self, provider_id: str) -> None:
        """Unregister a provider."""
        if provider_id in self._providers:
            del self._providers[provider_id]

    def get(self, provider_id: str) -> Optional[ProductSearchProvider]:
        """Get provider by identifier."""
        return self._providers.get(provider_id)

    def list_providers(self) -> List[ProductSearchProvider]:
        """List all registered providers."""
        return list(self._providers.values())

    async def get_all_statuses(self) -> List[Dict[str, Any]]:
        """Get connectivity and health status across all registered providers."""
        tasks = [provider.get_provider_status() for provider in self._providers.values()]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        statuses = []
        for provider, res in zip(self._providers.values(), results):
            if isinstance(res, Exception):
                statuses.append({
                    "provider_id": provider.provider_id,
                    "display_name": provider.display_name,
                    "status": "degraded",
                    "connected": False,
                    "error": str(res),
                    "is_demo": getattr(provider, "provider_id", "") == "demo_marketplace",
                })
            else:
                statuses.append(res)
        return statuses

    async def _execute_with_retry(
        self,
        provider: ProductSearchProvider,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        timeout_override: Optional[float] = None,
    ) -> List[NormalizedProductOffer]:
        """Execute search with timeout and exponential backoff retry for transient errors."""
        max_attempts = settings.PROVIDER_MAX_RETRIES + 1
        timeout = timeout_override or settings.PROVIDER_TIMEOUT_SECONDS

        for attempt in range(1, max_attempts + 1):
            try:
                # Enforce strict provider timeout
                return await asyncio.wait_for(
                    provider.search_products(query, filters),
                    timeout=timeout,
                )
            except asyncio.TimeoutError:
                logger.warning(
                    f"Provider {provider.provider_id} timed out after {timeout}s (attempt {attempt}/{max_attempts})"
                )
                if attempt == max_attempts:
                    raise TimeoutError(f"Provider {provider.provider_id} timed out after {timeout}s.")
            except (httpx.NetworkError, httpx.TimeoutException, ConnectionError) as net_err:
                logger.warning(
                    f"Transient network error on {provider.provider_id} (attempt {attempt}/{max_attempts}): {net_err}"
                )
                if attempt == max_attempts:
                    raise
                await asyncio.sleep(0.5 * attempt)
            except Exception as e:
                # Non-transient errors (e.g. 400 Bad Request) do not retry
                logger.error(f"Provider {provider.provider_id} error: {e}")
                raise

        return []

    async def search_all(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> tuple[List[NormalizedProductOffer], List[str], List[str], bool]:
        """Query active providers concurrently.

        Returns (combined_offers, providers_contacted, providers_failed, is_demo_mode).
        Never allows a single provider's failure to crash the search.
        Falls back to Demo Mode when no live providers are connected.
        """
        # Determine live eligible providers
        live_providers = []
        for p in self._providers.values():
            if p.provider_id != "demo_marketplace":
                # Check if provider is connected
                if hasattr(p, "is_connected") and p.is_connected():
                    live_providers.append(p)

        target_providers = []
        is_demo_mode = False

        if live_providers:
            # Query active live marketplace providers
            target_providers = live_providers
            is_demo_mode = False
            logger.info(f"Querying {len(target_providers)} live marketplace providers.")
        else:
            # Activate Demo Mode
            demo_provider = self._providers.get("demo_marketplace")
            if demo_provider:
                target_providers = [demo_provider]
            is_demo_mode = True
            logger.info("No live marketplace providers configured. Running in Demo Mode.")

        if not target_providers:
            return [], [], [], True

        # Run concurrently
        tasks = [self._execute_with_retry(p, query, filters) for p in target_providers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        combined_offers: List[NormalizedProductOffer] = []
        contacted: List[str] = []
        failed: List[str] = []

        for p, res in zip(target_providers, results):
            contacted.append(p.provider_id)
            if isinstance(res, Exception):
                logger.error(f"Search failed on provider '{p.provider_id}': {res}")
                failed.append(p.provider_id)
            elif isinstance(res, list):
                combined_offers.extend(res)

        # If live search returned zero results or all live providers failed, fallback to demo catalog
        if not combined_offers and not is_demo_mode:
            demo_p = self._providers.get("demo_marketplace")
            if demo_p:
                logger.info("Live providers yielded 0 offers. Supplying demo catalog fallback.")
                demo_offers = await demo_p.search_products(query, filters)
                combined_offers.extend(demo_offers)
                contacted.append("demo_marketplace")
                is_demo_mode = True

        return combined_offers, contacted, failed, is_demo_mode


provider_manager = ProviderManager()
