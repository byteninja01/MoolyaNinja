"""Google Shopping marketplace provider via SerpApi.

Implements the official Google Shopping search engine using SerpApi.
Endpoint: GET https://serpapi.com/search
engine=google_shopping, gl=in, hl=en
"""

from datetime import datetime, timezone
from decimal import Decimal
import re
from typing import Any, Dict, List, Optional
import httpx

from moolya.core.config import settings
from moolya.core.logging import logger
from moolya.integrations.providers.base import ProductSearchProvider
from moolya.schemas.product import NormalizedProductOffer
from moolya.services.normalizer import ProductNormalizer


class SerpApiProvider(ProductSearchProvider):
    """Google Shopping provider adapter using SerpApi."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = settings.SERPAPI_API_KEY if api_key is None else api_key
        self.endpoint = settings.SERPAPI_ENDPOINT

    @property
    def provider_id(self) -> str:
        return "serpapi_google_shopping"

    @property
    def display_name(self) -> str:
        return "Google Shopping (via SerpApi)"

    def is_connected(self) -> bool:
        """Check if provider credentials are configured."""
        return bool(self.api_key and len(self.api_key.strip()) > 5)

    async def get_provider_status(self) -> Dict[str, Any]:
        """Return connectivity and authorization status."""
        connected = self.is_connected()
        return {
            "provider_id": self.provider_id,
            "display_name": self.display_name,
            "status": "operational" if connected else "unavailable",
            "connected": connected,
            "reason": None if connected else "SERPAPI_API_KEY missing or not configured",
            "is_demo": False,
        }

    async def search_products(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[NormalizedProductOffer]:
        """Search products across Google Shopping India."""
        if not self.is_connected():
            logger.info("SerpApi API key not configured. Skipping SerpApi search.")
            return []

        params = {
            "engine": "google_shopping",
            "q": query,
            "gl": "in",
            "hl": "en",
            "api_key": self.api_key,
        }

        try:
            async with httpx.AsyncClient(timeout=settings.PROVIDER_TIMEOUT_SECONDS) as client:
                response = await client.get(self.endpoint, params=params)

                if response.status_code == 429:
                    logger.warning("SerpApi rate limit exceeded (429).")
                    return []
                response.raise_for_status()
                data = response.json()
                category = str((filters or {}).get("category") or "general")
                return self.parse_shopping_results(data, category=category)
        except Exception as e:
            logger.error(f"SerpApi query failed for '{query}': {e}")
            raise

    def parse_shopping_results(
        self,
        data: Dict[str, Any],
        category: str = "general",
    ) -> List[NormalizedProductOffer]:
        """Parse raw SerpApi JSON into NormalizedProductOffer models.

        Can be called directly on test fixtures.
        """
        results: List[NormalizedProductOffer] = []
        raw_items = data.get("shopping_results", [])

        now_utc = datetime.now(timezone.utc)

        for item in raw_items:
            try:
                title = item.get("title", "").strip()
                if not title:
                    continue

                # 1. Price extraction
                price_decimal = None
                if "extracted_price" in item and item["extracted_price"] is not None:
                    price_decimal = Decimal(str(item["extracted_price"])).quantize(Decimal("0.01"))
                elif "price" in item and item["price"]:
                    price_decimal = ProductNormalizer.normalize_price(item["price"])

                if price_decimal is None or price_decimal <= 0:
                    continue  # Skip items without price

                # 2. Merchant / Seller
                merchant = item.get("source") or item.get("seller") or "Google Shopping Merchant"

                # 3. Product URL
                url = item.get("link") or item.get("product_link") or "https://shopping.google.com"

                # 4. Delivery / Shipping cost (do NOT assume zero if missing!)
                shipping_cost = None
                delivery_info = item.get("delivery", "")
                if delivery_info:
                    delivery_lower = delivery_info.lower()
                    if "free delivery" in delivery_lower or "free shipping" in delivery_lower:
                        shipping_cost = Decimal("0.00")
                    else:
                        match = re.search(r"(?:₹|rs\.?)\s*(\d+(?:\.\d+)?)", delivery_info, re.IGNORECASE)
                        if match:
                            try:
                                shipping_cost = Decimal(match.group(1)).quantize(Decimal("0.01"))
                            except Exception:
                                shipping_cost = None

                # 5. Rating and reviews
                rating = float(item["rating"]) if "rating" in item and item["rating"] is not None else None
                reviews = int(item["reviews"]) if "reviews" in item and item["reviews"] is not None else None

                # 6. Brand and Model extraction from title
                detected_brand = ProductNormalizer.normalize_brand(
                    item.get("brand") or title.split()[0]
                )
                detected_model = title
                # Try cleaning up model name
                if title.lower().startswith(detected_brand.lower()):
                    detected_model = title[len(detected_brand):].strip()

                # 7. Variant attributes extraction
                variants: Dict[str, Any] = {}
                ram_match = re.search(r"(\d+)\s*(?:gb|mb)\s*ram", title, re.IGNORECASE)
                if ram_match:
                    variants["ram"] = f"{ram_match.group(1)}GB"
                storage_match = re.search(r"(\d+)\s*(?:gb|tb)\s*(?:storage|rom|ssd)?", title, re.IGNORECASE)
                if storage_match:
                    variants["storage"] = f"{storage_match.group(1)}GB"

                product_id = str(item.get("product_id") or item.get("position") or hash(url))

                offer = NormalizedProductOffer(
                    provider=merchant,
                    provider_product_id=product_id,
                    title=title,
                    brand=detected_brand,
                    model=detected_model[:128],
                    category=category,
                    variant_attributes=variants,
                    price=price_decimal,
                    currency="INR",
                    card_offer_text=SerpApiProvider._extract_card_offer_text(item),
                    rating=rating,
                    review_count=reviews,
                    shipping_cost=shipping_cost,
                    availability="in_stock",
                    image_url=item.get("thumbnail"),
                    product_url=url,
                    fetched_at=now_utc,
                    attribute_evidence={
                        "merchant_source": {"value": merchant, "source": "serpapi_google_shopping"},
                        "delivery_snippet": {"value": delivery_info, "source": "serpapi_delivery"},
                    },
                    data_source="serpapi_google_shopping",
                )
                results.append(ProductNormalizer.normalize_offer(offer))
            except Exception as e:
                logger.warning(f"Error parsing SerpApi item: {e}")
                continue

        return results

    @staticmethod
    def _extract_card_offer_text(item: Dict[str, Any]) -> Optional[str]:
        """Return explicit card-discount text found in Google's listing snippet/extensions."""
        snippets = [item.get("snippet")]
        extensions = item.get("extensions", [])
        if isinstance(extensions, list):
            snippets.extend(extensions)
        elif isinstance(extensions, str):
            snippets.append(extensions)

        for value in snippets:
            if not isinstance(value, str):
                continue
            text = value.strip()
            normalized = text.lower()
            has_card_type = re.search(r"\b(?:credit|debit)\s+cards?\b", normalized)
            has_discount = re.search(r"\b(?:off|discount|cashback|cash\s+back|save)\b", normalized)
            if has_card_type and has_discount:
                return text

        return None

    async def get_product_details(self, product_id: str) -> Optional[NormalizedProductOffer]:
        """Fetch individual product details."""
        if not self.is_connected():
            return None
        # Google Shopping product details via SerpApi product engine
        params = {
            "engine": "google_product",
            "product_id": product_id,
            "gl": "in",
            "hl": "en",
            "api_key": self.api_key,
        }
        try:
            async with httpx.AsyncClient(timeout=settings.PROVIDER_TIMEOUT_SECONDS) as client:
                res = await client.get(self.endpoint, params=params)
                if res.status_code == 200:
                    data = res.json()
                    parsed = self.parse_shopping_results(data)
                    return parsed[0] if parsed else None
        except Exception as e:
            logger.warning(f"SerpApi detail lookup failed for {product_id}: {e}")
        return None
