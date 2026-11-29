"""Provider interfaces, manager, and implementations."""

from moolya.integrations.providers.amazon import AmazonProvider
from moolya.integrations.providers.base import ProductSearchProvider
from moolya.integrations.providers.demo import DemoMarketplaceProvider
from moolya.integrations.providers.flipkart import FlipkartProvider
from moolya.integrations.providers.manager import ProviderManager, provider_manager
from moolya.integrations.providers.meesho import MeeshoProvider
from moolya.integrations.providers.registry import ProviderRegistry, provider_registry
from moolya.integrations.providers.serpapi import SerpApiProvider

__all__ = [
    "ProductSearchProvider",
    "DemoMarketplaceProvider",
    "SerpApiProvider",
    "AmazonProvider",
    "FlipkartProvider",
    "MeeshoProvider",
    "ProviderManager",
    "provider_manager",
    "ProviderRegistry",
    "provider_registry",
]
