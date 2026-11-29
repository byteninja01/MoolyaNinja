"""Unit tests for product normalization."""

from decimal import Decimal
from moolya.schemas.product import NormalizedProductOffer
from moolya.services.normalizer import ProductNormalizer


def test_brand_normalization():
    """Verify brand canonicalization."""
    assert ProductNormalizer.normalize_brand("oneplus") == "OnePlus"
    assert ProductNormalizer.normalize_brand("one plus") == "OnePlus"
    assert ProductNormalizer.normalize_brand("samsung electronics") == "Samsung"
    assert ProductNormalizer.normalize_brand("apple inc") == "Apple"
    assert ProductNormalizer.normalize_brand("boat lifestyle") == "boAt"


def test_category_normalization():
    """Verify category standardisation."""
    assert ProductNormalizer.normalize_category("smartphones") == "smartphone"
    assert ProductNormalizer.normalize_category("cell phone") == "smartphone"
    assert ProductNormalizer.normalize_category("gaming laptop") == "laptop"
    assert ProductNormalizer.normalize_category("tws") == "audio_headphones"


def test_currency_and_price_formatting():
    """Verify currency and price parsing to 2 decimal places."""
    assert ProductNormalizer.normalize_currency("rs.") == "INR"
    assert ProductNormalizer.normalize_currency("₹") == "INR"
    assert ProductNormalizer.normalize_currency("USD") == "USD"

    assert ProductNormalizer.normalize_price("₹ 24,999.00") == Decimal("24999.00")
    assert ProductNormalizer.normalize_price(24999) == Decimal("24999.00")
    assert ProductNormalizer.normalize_price(None) == Decimal("0.00")


def test_normalize_offer_preserves_identifiers():
    """Verify offer normalization preserves original provider IDs and URLs."""
    raw_offer = NormalizedProductOffer(
        provider="amazon_in",
        provider_product_id="B0CZDLT2S3",
        title="oneplus nord ce 4 5g",
        brand="oneplus",
        model="Nord CE 4 5G",
        category="mobile phones",
        variant_attributes={"RAM": "8GB", "Storage": "128GB"},
        price=Decimal("24999"),
        currency="INR",
        product_url="https://amazon.in/dp/B0CZDLT2S3",
        data_source="provider_api",
    )

    normalized = ProductNormalizer.normalize_offer(raw_offer)

    assert normalized.provider == "amazon_in"
    assert normalized.provider_product_id == "B0CZDLT2S3"
    assert normalized.brand == "OnePlus"
    assert normalized.category == "smartphone"
    assert normalized.variant_attributes == {"ram": "8GB", "storage": "128GB"}
    assert normalized.price == Decimal("24999.00")
    assert normalized.product_url == "https://amazon.in/dp/B0CZDLT2S3"
