"""v1 API router definition."""

from fastapi import APIRouter
from moolya.api.v1.endpoints import actions, health, providers, pulse, shopper, voice

api_router = APIRouter()

# Include endpoints
api_router.include_router(health.router)
api_router.include_router(providers.router)
api_router.include_router(shopper.router)
api_router.include_router(voice.router)
api_router.include_router(pulse.router)
api_router.include_router(actions.router)
