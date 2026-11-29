"""Price engine for accurate e-commerce cost calculations.

Calculates:
effective_price = listed_price + shipping_cost + mandatory_fees - verified_discounts

Uses Decimal and integer paise representation to prevent floating point inaccuracies.
Does NOT assume unavailable shipping cost is zero.
"""

from decimal import Decimal
from typing import Optional
from moolya.schemas.comparison import PriceBreakdown


class PriceEngine:
    """Computes exact monetary effective prices and breakdowns."""

    @staticmethod
    def calculate_effective_price(
        listed_price: Decimal,
        shipping_cost: Optional[Decimal] = None,
        mandatory_fees: Decimal = Decimal("0.00"),
        verified_discounts: Decimal = Decimal("0.00"),
        currency: str = "INR",
    ) -> PriceBreakdown:
        """Calculate the true effective price for a customer.

        Critical rule:
        If shipping_cost is None, shipping is UNKNOWN.
        We do NOT assume it is zero; we calculate the known base cost and flag
        shipping_known=False.
        """
        # Quantize all inputs to 2 decimal places
        two_places = Decimal("0.01")
        clean_listed = listed_price.quantize(two_places)
        clean_fees = mandatory_fees.quantize(two_places)
        clean_discounts = verified_discounts.quantize(two_places)

        shipping_known = shipping_cost is not None
        clean_shipping = (
            shipping_cost.quantize(two_places) if shipping_known else Decimal("0.00")
        )

        # effective_price = listed_price + shipping + mandatory_fees - verified_discounts
        effective = clean_listed + clean_shipping + clean_fees - clean_discounts
        if effective < Decimal("0.00"):
            effective = Decimal("0.00")

        effective = effective.quantize(two_places)
        # Integer paise representation (1 INR = 100 paise)
        effective_paise = int(effective * 100)

        return PriceBreakdown(
            listed_price=clean_listed,
            shipping_cost=clean_shipping if shipping_known else None,
            shipping_known=shipping_known,
            mandatory_fees=clean_fees,
            verified_discounts=clean_discounts,
            effective_price=effective,
            effective_price_paise=effective_paise,
            currency=currency,
        )


price_engine = PriceEngine()
