"""Unit tests for the price engine."""

from decimal import Decimal
from moolya.services.price_engine import PriceEngine


def test_price_engine_standard_calculation():
    """Verify effective_price = listed + shipping + fees - discounts."""
    breakdown = PriceEngine.calculate_effective_price(
        listed_price=Decimal("24999.00"),
        shipping_cost=Decimal("150.00"),
        mandatory_fees=Decimal("49.00"),
        verified_discounts=Decimal("1000.00"),
    )

    # 24999 + 150 + 49 - 1000 = 24198.00
    assert breakdown.effective_price == Decimal("24198.00")
    assert breakdown.effective_price_paise == 2419800
    assert breakdown.shipping_known is True
    assert breakdown.shipping_cost == Decimal("150.00")


def test_price_engine_unknown_shipping_never_assumes_zero():
    """CRITICAL REQUIREMENT: Do not assume an unavailable shipping cost is zero."""
    breakdown = PriceEngine.calculate_effective_price(
        listed_price=Decimal("19999.00"),
        shipping_cost=None,  # Shipping unknown
        mandatory_fees=Decimal("0.00"),
        verified_discounts=Decimal("500.00"),
    )

    assert breakdown.shipping_known is False
    assert breakdown.shipping_cost is None
    # Base effective price calculated from known components: 19999 - 500 = 19499.00
    assert breakdown.effective_price == Decimal("19499.00")
    assert breakdown.effective_price_paise == 1949900


def test_price_engine_handles_integer_and_float_precision():
    """Verify Decimal prevents floating-point inaccuracies."""
    breakdown = PriceEngine.calculate_effective_price(
        listed_price=Decimal("99.99"),
        shipping_cost=Decimal("0.01"),
    )
    assert breakdown.effective_price == Decimal("100.00")
    assert breakdown.effective_price_paise == 10000
