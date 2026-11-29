"""Meesho marketplace connector placeholder.

IMPORTANT INTEGRATION POLICY:
Moolya prohibits unauthorized web scraping. Meesho integration is strictly
disabled until an official provider/API agreement is authorized.
Never pretend or claim live Meesho connectivity when unavailable.
"""

from typing import Any, Dict, List, Optional
from moolya.core.config import settings
from moolya.integrations.providers.base import ProductSearchProvider
from moolya.schemas.product import NormalizedProductOffer


class MeeshoProvider(ProductSearchProvider):
    """Authorized Meesho API provider adapter (disabled by policy unless officially configured)."""

    def __init__(self, enabled: Optional[bool] = None, api_key: Optional[str] = None):
        self.enabled = enabled if enabled is not None else settings.MEESHO_PROVIDER_ENABLED
        self.api_key = api_key or settings.MEESHO_PROVIDER_API_KEY

    @property
    def provider_id(self) -> str:
        return "meesho_in"

    @property
    def display_name(self) -> str:
        return "Meesho"

    def is_connected(self) -> bool:
        """Check if authorized connector is active."""
        return bool(self.enabled and self.api_key and len(self.api_key.strip()) > 5)

    async def get_provider_status(self) -> Dict[str, Any]:
        """Report genuine Meesho status. Never falsely claim connectivity."""
        connected = self.is_connected()
        return {
            "provider_id": self.provider_id,
            "display_name": self.display_name,
            "status": "operational" if connected else "disabled",
            "connected": connected,
            "reason": (
                None
                if connected
                else "Official Meesho API partner connector not activated. Scraping is prohibited under Moolya policy."
            ),
            "is_demo": False,
        }

    async def search_products(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[NormalizedProductOffer]:
        """Search products when authorized connector is present."""
        if not self.is_connected():
            return []
        # When official Meesho partner API is granted, call authorized endpoint
        return []

    async def get_product_details(self, product_id: str) -> Optional[NormalizedProductOffer]:
        """Get product details when authorized."""
        return None
