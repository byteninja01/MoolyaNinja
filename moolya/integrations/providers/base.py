"""Abstract interface for product search providers."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from moolya.schemas.product import NormalizedProductOffer


class ProductSearchProvider(ABC):
    """Abstract base class for all external and demo e-commerce providers."""

    @property
    @abstractmethod
    def provider_id(self) -> str:
        """Unique identifier for this provider (e.g. 'demo_marketplace', 'amazon_in')."""
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable name of provider."""
        pass

    @abstractmethod
    async def search_products(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[NormalizedProductOffer]:
        """Search products matching the query and optional filters."""
        pass

    @abstractmethod
    async def get_product_details(
        self,
        product_id: str,
    ) -> Optional[NormalizedProductOffer]:
        """Fetch detailed information for a specific product ID."""
        pass

    @abstractmethod
    async def get_provider_status(self) -> Dict[str, Any]:
        """Return operational status, latency, and health check for provider."""
        pass
