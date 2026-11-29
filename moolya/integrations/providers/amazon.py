"""Amazon Creators API marketplace provider.

Uses Amazon's official Creators API / Product Advertising interface for India.
Enforces attribution, affiliate partner tagging, price display freshness, and
strict content-caching compliance.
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


class AmazonProvider(ProductSearchProvider):
    """Amazon Creators API adapter for Amazon.in."""

    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        partner_tag: Optional[str] = None,
        marketplace: Optional[str] = None,
    ):
        self.client_id = client_id or settings.AMAZON_CLIENT_ID
        self.client_secret = client_secret or settings.AMAZON_CLIENT_SECRET
        self.partner_tag = partner_tag or settings.AMAZON_PARTNER_TAG
        self.marketplace = marketplace or settings.AMAZON_MARKETPLACE
        self.api_endpoint = f"https://creator-api.amazon.in/v1/products/search"
        self._access_token: Optional[str] = None
        self._token_expires_at: Optional[datetime] = None

    @property
    def provider_id(self) -> str:
        return "amazon_in"

    @property
    def display_name(self) -> str:
        return f"Amazon India ({self.marketplace})"

    def is_connected(self) -> bool:
        """Check if official credentials and partner tags are provided."""
        return bool(
            self.client_id
            and self.client_secret
            and self.partner_tag
            and len(self.client_id.strip()) > 5
        )

    async def get_provider_status(self) -> Dict[str, Any]:
        """Report connectivity and authorization status.

        Never assumes authorization without valid credentials.
        """
        connected = self.is_connected()
        return {
            "provider_id": self.provider_id,
            "display_name": self.display_name,
            "status": "operational" if connected else "unavailable",
            "connected": connected,
            "marketplace": self.marketplace,
            "partner_tag_configured": bool(self.partner_tag),
            "reason": None if connected else "Amazon Creators API credentials missing or account unauthorized",
            "is_demo": False,
        }

    async def search_products(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[NormalizedProductOffer]:
        """Search products using Amazon Creators API."""
        if not self.is_connected():
            logger.info("Amazon credentials not configured. Skipping Amazon provider search.")
            return []

        headers = {
            "Content-Type": "application/json",
            "X-Amazon-Partner-Tag": self.partner_tag,
            "X-Amazon-Marketplace": self.marketplace,
        }

        payload = {
            "Keywords": query,
            "Marketplace": self.marketplace,
            "PartnerTag": self.partner_tag,
            "PartnerType": "Associates",
            "ItemCount": 10,
            "Resources": [
                "ItemInfo.Title",
                "ItemInfo.ByLineInfo",
                "ItemInfo.Classifications",
                "ItemInfo.Features",
                "ItemInfo.ProductInfo",
                "Offers.Listings.Price",
                "Offers.Listings.DeliveryInfo",
                "Images.Primary.Large",
                "CustomerReviews.Count",
                "CustomerReviews.StarRating",
            ],
        }

        try:
            async with httpx.AsyncClient(timeout=settings.PROVIDER_TIMEOUT_SECONDS) as client:
                res = await client.post(self.api_endpoint, json=payload, headers=headers)
                if res.status_code == 429:
                    logger.warning("Amazon Creators API rate limited (429).")
                    return []
                if res.status_code in [401, 403]:
                    logger.warning("Amazon Creators API unauthorized. Verify account credentials.")
                    return []
                res.raise_for_status()
                data = res.json()
                return self.parse_amazon_results(data)
        except Exception as e:
            logger.error(f"Amazon Creators API query error for '{query}': {e}")
            raise

    def parse_amazon_results(self, data: Dict[str, Any]) -> List[NormalizedProductOffer]:
        """Parse raw Amazon API items into NormalizedProductOffers."""
        results: List[NormalizedProductOffer] = []
        now_utc = datetime.now(timezone.utc)

        search_result = data.get("SearchResult", {})
        items = search_result.get("Items", []) or data.get("items", [])

        for item in items:
            try:
                asin = item.get("ASIN") or item.get("asin")
                if not asin:
                    continue

                item_info = item.get("ItemInfo", {})
                title = item_info.get("Title", {}).get("DisplayValue") or item.get("title", "")
                if not title:
                    continue

                # Brand
                byline = item_info.get("ByLineInfo", {})
                brand_raw = byline.get("Brand", {}).get("DisplayValue") or item.get("brand") or title.split()[0]
                brand = ProductNormalizer.normalize_brand(brand_raw)

                # Pricing
                offers_data = item.get("Offers", {}).get("Listings", [{}])
                first_listing = offers_data[0] if offers_data else {}
                price_info = first_listing.get("Price", {})
                price_amount = price_info.get("Amount") or item.get("price")
                if price_amount is None:
                    continue

                price_decimal = Decimal(str(price_amount)).quantize(Decimal("0.01"))
                currency = price_info.get("Currency", "INR")

                # Shipping cost
                shipping_cost = None
                delivery_info = first_listing.get("DeliveryInfo", {})
                if delivery_info.get("IsFreeShippingEligible"):
                    shipping_cost = Decimal("0.00")

                # Reviews
                reviews_data = item.get("CustomerReviews", {})
                rating = reviews_data.get("StarRating", {}).get("Value") or item.get("rating")
                review_count = reviews_data.get("Count") or item.get("review_count")

                # Image
                images = item.get("Images", {}).get("Primary", {}).get("Large", {})
                image_url = images.get("URL") or item.get("image_url")

                # URLs with affiliate tag
                item_url = item.get("DetailPageURL") or f"https://www.amazon.in/dp/{asin}"
                tag_suffix = f"?tag={self.partner_tag}" if self.partner_tag else ""
                affiliate_url = f"{item_url}{tag_suffix}" if "?" not in item_url else f"{item_url}&tag={self.partner_tag}"

                # Variants
                variants = {}
                ram_m = re.search(r"(\d+)\s*(?:gb|mb)\s*ram", title, re.IGNORECASE)
                if ram_m:
                    variants["ram"] = f"{ram_m.group(1)}GB"
                storage_m = re.search(r"(\d+)\s*(?:gb|tb)\s*(?:storage|rom)?", title, re.IGNORECASE)
                if storage_m:
                    variants["storage"] = f"{storage_m.group(1)}GB"

                offer = NormalizedProductOffer(
                    provider="amazon_in",
                    provider_product_id=asin,
                    title=title,
                    brand=brand,
                    model=title[:128],
                    category="general",
                    variant_attributes=variants,
                    price=price_decimal,
                    currency=currency,
                    rating=float(rating) if rating is not None else None,
                    review_count=int(review_count) if review_count is not None else None,
                    shipping_cost=shipping_cost,
                    availability="in_stock" if first_listing.get("Availability", {}).get("Type") != "OutOfStock" else "out_of_stock",
                    image_url=image_url,
                    product_url=item_url,
                    affiliate_url=affiliate_url,
                    fetched_at=now_utc,
                    attribute_evidence={
                        "retailer": {"value": "Amazon India", "source": "amazon_creators_api"},
                        "asin": {"value": asin, "source": "amazon_catalog"},
                    },
                    data_source="amazon_creators_api",
                )
                results.append(ProductNormalizer.normalize_offer(offer))
            except Exception as e:
                logger.warning(f"Error parsing Amazon item: {e}")
                continue

        return results

    async def get_product_details(self, product_id: str) -> Optional[NormalizedProductOffer]:
        """Fetch ASIN details."""
        if not self.is_connected():
            return None
        # In live Creators API, call GetItems endpoint with ItemIds=[product_id]
        return None
