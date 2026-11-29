"""Specification evidence service.

Maintains auditable traces of verified product attributes and prevents
hallucinated specifications by explicitly representing missing specs as 'unknown'.
"""

from typing import Any, Dict, List, Optional
from moolya.schemas.product import NormalizedProductOffer


class SpecEvidenceService:
    """Manages attribute verification evidence and detection of unknown attributes."""

    STANDARD_CRITICAL_SPECS = [
        "processor",
        "battery",
        "camera",
        "ram",
        "storage",
        "display",
        "charging",
    ]

    @classmethod
    def get_verified_attribute(
        cls,
        offer: NormalizedProductOffer,
        attr_name: str,
    ) -> Optional[Dict[str, Any]]:
        """Retrieve verified attribute record (value + evidence source).

        Returns None if attribute is unverified / unknown.
        """
        # 1. Check attribute_evidence dict
        if offer.attribute_evidence and attr_name in offer.attribute_evidence:
            record = offer.attribute_evidence[attr_name]
            if isinstance(record, dict) and "value" in record:
                return record
            return {"value": str(record), "source": "provider_evidence"}

        # 2. Check variant_attributes
        if attr_name in offer.variant_attributes:
            return {
                "value": str(offer.variant_attributes[attr_name]),
                "source": "sku_variant_attribute",
            }

        return None

    @classmethod
    def audit_offer_specs(
        cls,
        offer: NormalizedProductOffer,
        required_specs: Optional[List[str]] = None,
    ) -> tuple[Dict[str, Any], List[str]]:
        """Audit specifications on an offer.

        Returns (verified_evidence_dict, missing_unknown_specs).
        """
        specs_to_check = required_specs or cls.STANDARD_CRITICAL_SPECS
        verified: Dict[str, Any] = {}
        missing: List[str] = []

        for spec in specs_to_check:
            record = cls.get_verified_attribute(offer, spec)
            if record:
                verified[spec] = record
            else:
                missing.append(spec)

        return verified, missing
