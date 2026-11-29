"""Provider status endpoint."""

from typing import Any, Dict, List
from fastapi import APIRouter
from moolya.integrations.providers.registry import provider_registry

router = APIRouter()


@router.get("/providers/status", tags=["Providers"])
async def get_providers_status() -> List[Dict[str, Any]]:
    """Return operational health status from all registered marketplace providers."""
    return await provider_registry.get_all_statuses()
