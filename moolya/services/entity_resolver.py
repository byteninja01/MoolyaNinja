"""Entity resolution service.

Identifies and links identical products across different merchants and providers.

Matching Rules:
1. Exact GTIN/EAN/MPN matching if present on both sides.
2. Canonical Brand + Model + strict Variant Attributes matching.
3. RapidFuzz title similarity is ONLY used as a candidate-matching aid, NEVER to
   override conflicting variant specifications.
4. INCOMPATIBLE VARIANTS (e.g. 8GB vs 12GB RAM, 128GB vs 256GB storage)
   MUST NEVER BE MERGED.
"""

import hashlib
import re
from typing import Any, Dict, List, Optional
from rapidfuzz import fuzz

from moolya.core.config import settings
from moolya.schemas.product import NormalizedProductOffer
from moolya.services.normalizer import ProductNormalizer


class ResolvedProductEntity:
    """Canonical representation of an identical product model and variant.

    Groups multiple merchant offers for the exact same physical product.
    """

    def __init__(
        self,
        entity_id: str,
        canonical_brand: str,
        canonical_model: str,
        canonical_category: str,
        variant_attributes: Dict[str, Any],
        gtin: Optional[str] = None,
        ean: Optional[str] = None,
        mpn: Optional[str] = None,
    ):
        self.entity_id = entity_id
        self.canonical_brand = canonical_brand
        self.canonical_model = canonical_model
        self.canonical_category = canonical_category
        self.variant_attributes = variant_attributes
        self.gtin = gtin
        self.ean = ean
        self.mpn = mpn
        self.offers: List[NormalizedProductOffer] = []

    def add_offer(self, offer: NormalizedProductOffer) -> None:
        self.offers.append(offer)

    @property
    def canonical_title(self) -> str:
        """Construct canonical title from canonical fields and variants."""
        var_parts = [f"{k.upper()}: {v}" for k, v in sorted(self.variant_attributes.items())]
        var_str = f" ({', '.join(var_parts)})" if var_parts else ""
        return f"{self.canonical_brand} {self.canonical_model}{var_str}"


class EntityResolver:
    """Performs strict entity resolution on normalized product offers."""

    @staticmethod
    def _create_entity_id(
        brand: str,
        model: str,
        variants: Dict[str, Any],
        gtin: Optional[str] = None,
    ) -> str:
        """Create deterministic entity ID."""
        if gtin:
            return f"ent_gtin_{gtin}"
        # Canonical string of brand + model + sorted variant key-values
        clean_brand = brand.strip().lower()
        clean_model = re.sub(r"[^\w\s]", "", model.strip().lower())
        sorted_vars = sorted(f"{k.lower()}={str(v).lower()}" for k, v in variants.items())
        var_repr = ";".join(sorted_vars)
        token = f"{clean_brand}:{clean_model}:{var_repr}"
        h = hashlib.sha256(token.encode("utf-8")).hexdigest()[:12]
        return f"ent_{h}"

    @classmethod
    def are_variants_compatible(cls, v1: Dict[str, Any], v2: Dict[str, Any]) -> bool:
        """Check if two sets of variant specifications are strictly compatible.

        Never merge if key specifications (RAM, Storage, GPU, Screen Size) conflict!
        """
        critical_variant_keys = ["ram", "storage", "cpu", "gpu", "size", "screen_size"]

        for k in critical_variant_keys:
            val1 = v1.get(k)
            val2 = v2.get(k)
            if val1 is not None and val2 is not None:
                # Normalize strings (e.g., '8gb' vs '8 gb')
                clean1 = re.sub(r"\s+", "", str(val1).lower())
                clean2 = re.sub(r"\s+", "", str(val2).lower())
                if clean1 != clean2:
                    return False
        return True

    @classmethod
    def offers_match_exactly(
        cls,
        o1: NormalizedProductOffer,
        o2: NormalizedProductOffer,
    ) -> bool:
        """Determine if two offers represent the exact same SKU."""
        # 1. Exact Global Identifier match (GTIN / EAN)
        if o1.gtin and o2.gtin and o1.gtin == o2.gtin:
            return True
        if o1.ean and o2.ean and o1.ean == o2.ean:
            return True
        if o1.mpn and o2.mpn and o1.mpn == o2.mpn and o1.brand.lower() == o2.brand.lower():
            return True

        # 2. Strict variant compatibility check first
        if not cls.are_variants_compatible(o1.variant_attributes, o2.variant_attributes):
            return False

        # 3. Brand comparison
        if o1.brand.lower() != o2.brand.lower():
            return False

        # 4. Model comparison (exact or high fuzzy similarity aided by RapidFuzz)
        m1 = re.sub(r"[^\w\s]", "", o1.model.strip().lower())
        m2 = re.sub(r"[^\w\s]", "", o2.model.strip().lower())
        if m1 == m2:
            return True

        # Candidate-matching aid: RapidFuzz title similarity only if models are close
        model_sim = fuzz.ratio(m1, m2)
        if model_sim >= settings.FUZZY_MATCH_THRESHOLD:
            # Also require high title token set ratio
            title_sim = fuzz.token_set_ratio(o1.title.lower(), o2.title.lower())
            if title_sim >= 90.0:
                return True

        return False

    @classmethod
    def resolve(cls, offers: List[NormalizedProductOffer]) -> List[ResolvedProductEntity]:
        """Group a list of offers into distinct ResolvedProductEntity clusters."""
        entities: List[ResolvedProductEntity] = []

        for raw_offer in offers:
            # Standardize offer first
            offer = ProductNormalizer.normalize_offer(raw_offer)

            matched_entity = None
            for entity in entities:
                # Compare against the entity's first offer
                first_offer = entity.offers[0]
                if cls.offers_match_exactly(offer, first_offer):
                    matched_entity = entity
                    break

            if matched_entity:
                matched_entity.add_offer(offer)
            else:
                ent_id = cls._create_entity_id(
                    offer.brand,
                    offer.model,
                    offer.variant_attributes,
                    gtin=offer.gtin,
                )
                new_entity = ResolvedProductEntity(
                    entity_id=ent_id,
                    canonical_brand=offer.brand,
                    canonical_model=offer.model,
                    canonical_category=offer.category,
                    variant_attributes=offer.variant_attributes,
                    gtin=offer.gtin,
                    ean=offer.ean,
                    mpn=offer.mpn,
                )
                new_entity.add_offer(offer)
                entities.append(new_entity)

        return entities


entity_resolver = EntityResolver()
