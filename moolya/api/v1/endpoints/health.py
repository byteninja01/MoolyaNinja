"""Health check endpoint."""

from typing import Any, Dict
from fastapi import APIRouter
from moolya.core.config import settings
from moolya.integrations.providers.registry import provider_registry

router = APIRouter()


@router.get("/health", tags=["System"])
async def health_check() -> Dict[str, Any]:
    """Health check endpoint reporting system, environment, and provider status."""
    providers = provider_registry.list_providers()
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "app_env": settings.APP_ENV,
        "active_providers_count": len(providers),
        "active_providers": [p.provider_id for p in providers],
        "model_configured": settings.GEMINI_MODEL,
        "serpapi_configured": bool(settings.SERPAPI_API_KEY),
        "amazon_configured": bool(settings.AMAZON_CLIENT_ID and settings.AMAZON_CLIENT_SECRET),
        "flipkart_configured": bool(settings.FLIPKART_AFFILIATE_ID and settings.FLIPKART_AFFILIATE_TOKEN),
        "meesho_configured": bool(settings.MEESHO_PROVIDER_ENABLED and settings.MEESHO_PROVIDER_API_KEY),
        "gnani_configured": bool(settings.GNANI_API_KEY_ID),
        "gemini_configured": bool(settings.GEMINI_API_KEY),
    }
