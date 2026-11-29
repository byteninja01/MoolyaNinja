"""Flipkart Affiliate API marketplace provider.

Uses the official Flipkart Affiliate REST API with Fk-Affiliate headers.
Preserves original product and affiliate URLs with tracking tags.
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


class FlipkartProvider(ProductSearchProvider):
    """Flipkart Affiliate API adapter."""

    def __init__(
        self,
        affiliate_id: Optional[str] = None,
        affiliate_token: Optional[str] = None,
    ):
        self.affiliate_id = affiliate_id or settings.FLIPKART_AFFILIATE_ID
        self.affiliate_token = affiliate_token or settings.FLIPKART_AFFILIATE_TOKEN
        self.search_endpoint = "https://affiliate-api.flipkart.net/affiliate/1.0/search.json"
        self.product_endpoint = "https://affiliate-api.flipkart.net/affiliate/1.0/product.json"

    @property
    def provider_id(self) -> str:
        return "flipkart_in"

    @property
    def display_name(self) -> str:
        return "Flipkart Affiliate"

    def is_connected(self) -> bool:
        """Check if affiliate credentials are provided."""
        return bool(
            self.affiliate_id
            and self.affiliate_token
            and len(self.affiliate_id.strip()) > 3
        )

    async def get_provider_status(self) -> Dict[str, Any]:
        """Report connectivity and API health status."""
        connected = self.is_connected()
        return {
            "provider_id": self.provider_id,
            "display_name": self.display_name,
            "status": "operational" if connected else "unavailable",
            "connected": connected,
            "affiliate_id": self.affiliate_id if connected else None,
            "reason": None if connected else "FLIPKART_AFFILIATE_ID or FLIPKART_AFFILIATE_TOKEN missing",
            "is_demo": False,
        }

    async def search_products(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[NormalizedProductOffer]:
        """Search Flipkart products via official Affiliate search endpoint."""
        if not self.is_connected():
            logger.info("Flipkart credentials not configured. Skipping Flipkart search.")
            return []

        headers = {
            "Fk-Affiliate-Id": self.affiliate_id,
            "Fk-Affiliate-Token": self.affiliate_token,
            "Accept": "application/json",
        }

        params = {
            "query": query,
            "resultCount": 10,
        }

        try:
            async with httpx.AsyncClient(timeout=settings.PROVIDER_TIMEOUT_SECONDS) as client:
                res = await client.get(self.search_endpoint, params=params, headers=headers)
                if res.status_code == 429:
                    logger.warning("Flipkart Affiliate API rate limited (429).")
                    return []
                if res.status_code in [401, 403]:
                    logger.warning("Flipkart Affiliate API unauthorized.")
                    return []
                res.raise_for_status()
                data = res.json()
                return self.parse_flipkart_results(data)
        except Exception as e:
            logger.error(f"Flipkart search error for '{query}': {e}")
            raise

    def parse_flipkart_results(self, data: Dict[str, Any]) -> List[NormalizedProductOffer]:
        """Parse raw Flipkart Affiliate API response into NormalizedProductOffer models."""
        results: List[NormalizedProductOffer] = []
        now_utc = datetime.now(timezone.utc)

        products = data.get("products", []) or data.get("productInfoList", [])

        for item in products:
            try:
                base_info = item.get("productBaseInfo", {}) or item
                identifier = base_info.get("productIdentifier", {}) or {}
                product_id = identifier.get("productId") or item.get("fsn") or item.get("productId")
                if not product_id:
                    continue

                attributes = base_info.get("productAttributes", {}) or item
                title = attributes.get("title") or item.get("title", "")
                if not title:
                    continue

                # Brand
                raw_brand = attributes.get("productBrand") or item.get("brand") or title.split()[0]
                brand = ProductNormalizer.normalize_brand(raw_brand)

                # Price: selling price and maximum retail price (MRP)
                price_data = attributes.get("sellingPrice", {}) or {}
                amount = price_data.get("amount") or item.get("price")
                if amount is None:
                    continue
                price_decimal = Decimal(str(amount)).quantize(Decimal("0.01"))

                mrp_data = attributes.get("maximumRetailPrice", {}) or {}
                mrp_amount = mrp_data.get("amount") or item.get("original_price")
                mrp_decimal = Decimal(str(mrp_amount)).quantize(Decimal("0.01")) if mrp_amount else None

                # URLs
                product_url = attributes.get("productUrl") or item.get("product_url") or f"https://www.flipkart.com/p/item?pid={product_id}"
                affiliate_url = product_url  # Flipkart API returns pre-tagged affiliate links

                # Image
                image_urls = attributes.get("imageUrls", {})
                image_url = (
                    image_urls.get("400x400")
                    or image_urls.get("200x200")
                    or image_urls.get("unknown")
                    or item.get("image_url")
                )

                # In-stock
                in_stock = attributes.get("inStock", True)

                # Variants
                variants = {}
                ram_m = re.search(r"(\d+)\s*(?:gb|mb)\s*ram", title, re.IGNORECASE)
                if ram_m:
                    variants["ram"] = f"{ram_m.group(1)}GB"
                storage_m = re.search(r"(\d+)\s*(?:gb|tb)\s*(?:storage|rom)?", title, re.IGNORECASE)
                if storage_m:
                    variants["storage"] = f"{storage_m.group(1)}GB"

                offer = NormalizedProductOffer(
                    provider="flipkart_in",
                    provider_product_id=product_id,
                    title=title,
                    brand=brand,
                    model=title[:128],
                    category="general",
                    variant_attributes=variants,
                    price=price_decimal,
                    currency="INR",
                    original_price=mrp_decimal,
                    shipping_cost=Decimal("0.00") if price_decimal >= Decimal("500.00") else Decimal("40.00"),
                    availability="in_stock" if in_stock else "out_of_stock",
                    image_url=image_url,
                    product_url=product_url,
                    affiliate_url=affiliate_url,
                    fetched_at=now_utc,
                    attribute_evidence={
                        "retailer": {"value": "Flipkart", "source": "flipkart_affiliate_api"},
                        "fsn": {"value": product_id, "source": "flipkart_catalog"},
                    },
                    data_source="flipkart_affiliate_api",
                )
                results.append(ProductNormalizer.normalize_offer(offer))
            except Exception as e:
                logger.warning(f"Error parsing Flipkart item: {e}")
                continue

        return results

    async def get_product_details(self, product_id: str) -> Optional[NormalizedProductOffer]:
        """Fetch product details by FSN/ID."""
        if not self.is_connected():
            return None
        return None
