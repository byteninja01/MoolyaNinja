"""Service layer for shopping intent extraction."""

from typing import Optional
from moolya.core.logging import logger
from moolya.integrations.gemini.client import GeminiIntentClient, intent_client
from moolya.schemas.intent import IntentExtractionRequest, IntentExtractionResponse, ShoppingIntent


class IntentService:
    """Orchestrates intent extraction and caching/logging."""

    def __init__(self, client: Optional[GeminiIntentClient] = None):
        self.client = client or intent_client

    async def extract_intent(self, request: IntentExtractionRequest) -> IntentExtractionResponse:
        """Extract structured shopping intent from user query."""
        logger.info(f"Extracting intent for query: '{request.query}'")
        intent, latency_ms, model_used = self.client.extract_intent(
            query=request.query,
            preferred_currency=request.preferred_currency,
        )

        return IntentExtractionResponse(
            intent=intent,
            raw_query=request.query,
            extraction_latency_ms=round(latency_ms, 2),
            model_used=model_used,
        )


intent_service = IntentService()
