"""Preference ranking engine.

Evaluates candidate product entities against customer ShoppingIntent.
- Separates hard constraints from soft preferences.
- Filters out incompatible products.
- Scores remaining products against weighted customer priorities (camera, battery, etc.).
- Returns match reasons and unverified/missing specifications.
- Keeps exact-product merchant comparisons separate from comparisons of different models.
"""

from decimal import Decimal
import re
from typing import Any, Dict, List, Optional
from moolya.schemas.comparison import MerchantOffer, RankedProduct
from moolya.schemas.intent import ShoppingIntent
from moolya.services.entity_resolver import ResolvedProductEntity
from moolya.services.normalizer import ProductNormalizer
from moolya.services.price_engine import price_engine
from moolya.services.spec_evidence import SpecEvidenceService


class PreferenceRankingEngine:
    """Ranks resolved product entities according to explicit user intent."""

    @classmethod
    def rank_entities(
        cls,
        entities: List[ResolvedProductEntity],
        intent: ShoppingIntent,
    ) -> tuple[List[RankedProduct], int]:
        """Rank resolved entities against shopping intent.

        Returns (ranked_products, filtered_out_count).
        """
        ranked_items: List[RankedProduct] = []
        filtered_out = 0

        for entity in entities:
            # 1. Convert offers to MerchantOffers using PriceEngine
            merchant_offers = cls._build_merchant_offers(entity.offers)
            if not merchant_offers:
                filtered_out += 1
                continue

            # Best offer is lowest effective price among active merchant offers
            best_offer = min(merchant_offers, key=lambda m: m.price_breakdown.effective_price)

            # 2. Hard constraint filtering
            compatible, rejection_reason = cls._check_hard_constraints(
                entity=entity,
                best_offer=best_offer,
                intent=intent,
            )

            if not compatible:
                filtered_out += 1
                continue

            # 3. Soft preference scoring & priority weighting
            overall_score, priority_scores, match_reasons = cls._score_preferences(
                entity=entity,
                best_offer=best_offer,
                intent=intent,
            )

            # 4. Specification evidence & missing specs check
            verified_specs, missing_specs = SpecEvidenceService.audit_offer_specs(
                offer=entity.offers[0],
            )

            ranked_product = RankedProduct(
                entity_id=entity.entity_id,
                title=entity.canonical_title,
                brand=entity.canonical_brand,
                model=entity.canonical_model,
                category=entity.canonical_category,
                variant_attributes=entity.variant_attributes,
                best_offer=best_offer,
                all_merchant_offers=merchant_offers,
                overall_score=round(overall_score, 1),
                priority_scores=priority_scores,
                match_reasons=match_reasons,
                missing_specifications=missing_specs,
                evidence=verified_specs,
                compatible_with_constraints=True,
            )
            ranked_items.append(ranked_product)

        # Sort descending by overall match score
        ranked_items.sort(key=lambda r: r.overall_score, reverse=True)
        return ranked_items, filtered_out

    @classmethod
    def _build_merchant_offers(cls, offers: List[Any]) -> List[MerchantOffer]:
        """Build MerchantOffer list for an entity across different merchants."""
        merchant_offers: List[MerchantOffer] = []
        for o in offers:
            breakdown = price_engine.calculate_effective_price(
                listed_price=o.price,
                shipping_cost=o.shipping_cost,
                currency=o.currency,
            )
            merchant_offers.append(
                MerchantOffer(
                    provider=o.provider,
                    provider_product_id=o.provider_product_id,
                    product_url=o.product_url,
                    affiliate_url=o.affiliate_url,
                    price_breakdown=breakdown,
                    card_offer_text=o.card_offer_text,
                    rating=o.rating,
                    review_count=o.review_count,
                    availability=o.availability,
                    image_url=o.image_url,
                    data_source=o.data_source,
                )
            )
        return merchant_offers

    @classmethod
    def _check_hard_constraints(
        cls,
        entity: ResolvedProductEntity,
        best_offer: MerchantOffer,
        intent: ShoppingIntent,
    ) -> tuple[bool, Optional[str]]:
        """Check strict hard constraints. Return (is_compatible, reason_if_failed)."""
        effective_price = best_offer.price_breakdown.effective_price

        # A. Budget Maximum
        if intent.budget_max is not None:
            if effective_price > intent.budget_max:
                return False, f"Effective price {effective_price} exceeds maximum budget {intent.budget_max}"

        # B. Budget Minimum
        if intent.budget_min is not None:
            if effective_price < intent.budget_min:
                return False, f"Effective price {effective_price} is below minimum budget {intent.budget_min}"

        # C. Category constraint
        requested_category = ProductNormalizer.normalize_category(intent.category)
        product_category = ProductNormalizer.normalize_category(entity.canonical_category)
        if requested_category != "general" and product_category != "general":
            if product_category != requested_category:
                return False, f"Category mismatch: expected {requested_category}, got {product_category}"

        # D. Brand constraint (if specified in hard_constraints)
        if "brand" in intent.hard_constraints and intent.brand_preferences:
            allowed_brands = [b.lower() for b in intent.brand_preferences]
            if entity.canonical_brand.lower() not in allowed_brands:
                return False, f"Brand {entity.canonical_brand} not in required brands: {intent.brand_preferences}"

        # E. Excluded attributes
        if intent.excluded_attributes:
            for excl in intent.excluded_attributes:
                if excl == "refurbished":
                    for off in entity.offers:
                        if "refurbished" in off.title.lower():
                            return False, "Offer contains excluded attribute: refurbished"

        return True, None

    @classmethod
    def _score_preferences(
        cls,
        entity: ResolvedProductEntity,
        best_offer: MerchantOffer,
        intent: ShoppingIntent,
    ) -> tuple[float, Dict[str, float], List[str]]:
        """Compute match score against customer priorities and soft preferences."""
        sample_offer = entity.offers[0]
        evidence = sample_offer.attribute_evidence or {}

        # Base score starts at 60 for surviving hard constraints
        base_score = 60.0
        priority_scores: Dict[str, float] = {}
        match_reasons: List[str] = []

        # If user defined priority weights
        if intent.priorities:
            weighted_points = 0.0

            for priority_name, weight in intent.priorities.items():
                p_name = priority_name.lower()
                component_score = 50.0  # Default neutral score for attribute

                # Camera priority
                if "camera" in p_name:
                    cam_rec = evidence.get("camera", {})
                    cam_val = str(cam_rec.get("value", "")).lower() if isinstance(cam_rec, dict) else str(cam_rec).lower()
                    if "ois" in cam_val or "sony" in cam_val or "50mp" in cam_val or "200mp" in cam_val:
                        component_score = 95.0
                        match_reasons.append(f"High-quality OIS camera ({cam_rec.get('value', '50MP+')}) aligns with camera priority.")
                    elif "mp" in cam_val:
                        component_score = 75.0
                    else:
                        component_score = 50.0

                # Battery priority
                elif "battery" in p_name:
                    bat_rec = evidence.get("battery", {})
                    bat_val = str(bat_rec.get("value", "")).lower() if isinstance(bat_rec, dict) else str(bat_rec).lower()
                    m = re.search(r"(\d{4,5})\s*mah", bat_val)
                    if m:
                        mah = int(m.group(1))
                        if mah >= 6000:
                            component_score = 98.0
                            match_reasons.append(f"Massive {mah}mAh battery strongly satisfies battery priority.")
                        elif mah >= 5500:
                            component_score = 92.0
                            match_reasons.append(f"Large {mah}mAh battery satisfies battery priority.")
                        elif mah >= 5000:
                            component_score = 85.0
                            match_reasons.append(f"Standard {mah}mAh all-day battery.")
                        else:
                            component_score = 65.0
                    else:
                        component_score = 60.0

                # Performance / Gaming priority
                elif "performance" in p_name or "gaming" in p_name:
                    proc_rec = evidence.get("processor", {}) or evidence.get("cpu", {})
                    proc_val = str(proc_rec.get("value", "")).lower() if isinstance(proc_rec, dict) else str(proc_rec).lower()
                    if any(chip in proc_val for chip in ["snapdragon 7", "snapdragon 8", "dimensity 7200", "dimensity 8", "i5-11", "rtx", "a16"]):
                        component_score = 92.0
                        match_reasons.append(f"Powerful processor ({proc_rec.get('value', 'High-speed chipset')}) supports smooth gaming.")
                    elif any(chip in proc_val for chip in ["snapdragon 6", "exynos 1380", "ryzen 5"]):
                        component_score = 80.0
                        match_reasons.append(f"Decent everyday processor ({proc_rec.get('value')}) with modest gaming capability.")
                    else:
                        component_score = 60.0

                # Display priority
                elif "display" in p_name or "screen" in p_name:
                    disp_rec = evidence.get("display", {})
                    disp_val = str(disp_rec.get("value", "")).lower() if isinstance(disp_rec, dict) else str(disp_rec).lower()
                    if "amoled" in disp_val or "120hz" in disp_val or "144hz" in disp_val:
                        component_score = 95.0
                        match_reasons.append("High refresh rate AMOLED display matches your display priority.")
                    else:
                        component_score = 65.0

                # Sound / ANC priority
                elif "sound" in p_name or "anc" in p_name:
                    anc_rec = evidence.get("anc", {})
                    if anc_rec:
                        component_score = 95.0
                        match_reasons.append("Active Noise Cancellation verified.")
                    else:
                        component_score = 60.0

                priority_scores[priority_name] = round(component_score, 1)
                weighted_points += component_score * weight

            # Combined score = 30% base compliance + 50% priority match + 20% rating/value
            rating_score = (best_offer.rating or 4.0) * 20.0  # 4.5 * 20 = 90
            overall = (0.25 * base_score) + (0.55 * weighted_points) + (0.20 * rating_score)
        else:
            # No specific priorities given, score based on customer rating and price value
            rating_score = (best_offer.rating or 4.0) * 20.0
            overall = 0.5 * base_score + 0.5 * rating_score
            match_reasons.append("Well-rated product in requested category.")

        # Cap overall score at 99.0
        overall = min(max(overall, 10.0), 99.0)

        # Brand preference bonus
        if intent.brand_preferences:
            if entity.canonical_brand.lower() in [b.lower() for b in intent.brand_preferences]:
                match_reasons.append(f"Preferred brand match: {entity.canonical_brand}.")

        return overall, priority_scores, match_reasons


ranking_engine = PreferenceRankingEngine()
