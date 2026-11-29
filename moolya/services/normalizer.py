"""Product normalization service.

Standardizes brand, category, price, and currency while preserving
provider-specific identifiers.
"""

from decimal import Decimal
import re
from typing import Any, Optional
from moolya.schemas.product import NormalizedProductOffer

# Canonical Brand Mapping
BRAND_CANONICAL_MAP = {
    "oneplus": "OnePlus",
    "one plus": "OnePlus",
    "1+": "OnePlus",
    "samsung": "Samsung",
    "samsung electronics": "Samsung",
    "apple": "Apple",
    "apple inc": "Apple",
    "xiaomi": "Xiaomi",
    "mi": "Xiaomi",
    "redmi": "Xiaomi",
    "realme": "Realme",
    "motorola": "Motorola",
    "moto": "Motorola",
    "google": "Google",
    "nothing": "Nothing",
    "iqoo": "iQOO",
    "sony": "Sony",
    "boat": "boAt",
    "boat lifestyle": "boAt",
    "lenovo": "Lenovo",
    "asus": "ASUS",
    "acer": "Acer",
    "dell": "Dell",
    "hp": "HP",
    "lg": "LG",
}

# Canonical Category Mapping
CATEGORY_CANONICAL_MAP = {
    "phone": "smartphone",
    "phones": "smartphone",
    "mobile": "smartphone",
    "mobiles": "smartphone",
    "mobile phone": "smartphone",
    "mobile phones": "smartphone",
    "smartphones": "smartphone",
    "smartphone": "smartphone",
    "cell phone": "smartphone",
    "cell phones": "smartphone",
    "handset": "smartphone",
    "handsets": "smartphone",
    "laptop": "laptop",
    "laptops": "laptop",
    "notebook": "laptop",
    "notebooks": "laptop",
    "laptop computer": "laptop",
    "laptop computers": "laptop",
    "gaming laptop": "laptop",
    "gaming laptops": "laptop",
    "earbuds": "audio_headphones",
    "earbud": "audio_headphones",
    "headphones": "audio_headphones",
    "headphone": "audio_headphones",
    "headset": "audio_headphones",
    "headsets": "audio_headphones",
    "tws": "audio_headphones",
    "audio": "audio_headphones",
    "tv": "television",
    "tvs": "television",
    "television": "television",
    "televisions": "television",
    "smart tv": "television",
    "smart tvs": "television",
    "led tv": "television",
    "watch": "smartwatch",
    "watches": "smartwatch",
    "smartwatch": "smartwatch",
    "smartwatches": "smartwatch",
    "smart watch": "smartwatch",
    "smart watches": "smartwatch",
}


class ProductNormalizer:
    """Normalizes raw or provider-specific product offer data."""

    @classmethod
    def normalize_brand(cls, raw_brand: str) -> str:
        """Standardize brand name to canonical casing and form."""
        if not raw_brand:
            return "Unknown"
        clean = raw_brand.strip().lower()
        return BRAND_CANONICAL_MAP.get(clean, raw_brand.strip().title())

    @classmethod
    def normalize_category(cls, raw_category: str) -> str:
        """Standardize category to canonical platform taxonomy."""
        if not raw_category:
            return "general"
        clean = raw_category.strip().lower()
        return CATEGORY_CANONICAL_MAP.get(clean, clean.replace(" ", "_"))

    @classmethod
    def normalize_currency(cls, currency: Optional[str]) -> str:
        """Normalize currency code (default INR)."""
        if not currency:
            return "INR"
        clean = currency.strip().upper()
        if clean in ["₹", "RS", "RS.", "INR"]:
            return "INR"
        if clean in ["$", "USD"]:
            return "USD"
        return clean

    @classmethod
    def normalize_price(cls, price: Any) -> Decimal:
        """Normalize price to Decimal with 2 decimal places."""
        if price is None:
            return Decimal("0.00")
        if isinstance(price, Decimal):
            return price.quantize(Decimal("0.01"))
        # Strip currency symbols and commas
        val_str = re.sub(r"[^\d.]", "", str(price))
        try:
            return Decimal(val_str).quantize(Decimal("0.01"))
        except Exception:
            return Decimal("0.00")

    @classmethod
    def normalize_offer(cls, offer: NormalizedProductOffer) -> NormalizedProductOffer:
        """Return a standardized copy of the offer."""
        normalized_brand = cls.normalize_brand(offer.brand)
        normalized_category = cls.normalize_category(offer.category)
        normalized_currency = cls.normalize_currency(offer.currency)
        normalized_price = cls.normalize_price(offer.price)
        normalized_original_price = (
            cls.normalize_price(offer.original_price)
            if offer.original_price is not None
            else None
        )
        normalized_shipping = (
            cls.normalize_price(offer.shipping_cost)
            if offer.shipping_cost is not None
            else None
        )

        # Standardize variant attribute keys to lowercase
        norm_variants = {
            k.strip().lower(): str(v).strip()
            for k, v in offer.variant_attributes.items()
        }

        return offer.model_copy(
            update={
                "brand": normalized_brand,
                "category": normalized_category,
                "currency": normalized_currency,
                "price": normalized_price,
                "original_price": normalized_original_price,
                "shipping_cost": normalized_shipping,
                "variant_attributes": norm_variants,
            }
        )
