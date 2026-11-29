"""Shopper Turn Orchestrator.

Implements the end-to-end intelligence pipeline:
Query / Voice Transcript
-> Gemini Intent Extraction
-> Query Planning
-> Parallel Multi-Provider Search
-> Product Normalisation
-> Entity Resolution
-> Specification Evidence Audit
-> Accurate Price Calculation
-> Preference-based Ranking
-> Grounded Explanation
-> (Optional) Gnani Voice Synthesis
-> Safe Outbound Redirection Links
"""

import base64
from datetime import datetime, timezone
import uuid
from typing import Any, Dict, List, Optional

from moolya.core.logging import logger
from moolya.integrations.gnani.tts_client import gnani_tts_client
from moolya.integrations.providers.manager import provider_manager
from moolya.schemas.comparison import RankedProduct
from moolya.schemas.turn import ComparisonGroup, ShopperTurnRequest, ShopperTurnResponse
from moolya.services.entity_resolver import entity_resolver
from moolya.services.intent_service import intent_service
from moolya.services.query_planner import query_planner
from moolya.services.ranking_engine import ranking_engine


class ShopperTurnService:
    """Coordinates the unified multi-stage customer shopping turn."""

    @staticmethod
    async def process_turn(request: ShopperTurnRequest) -> ShopperTurnResponse:
        """Process complete shopper turn."""
        turn_id = f"turn_{uuid.uuid4().hex[:12]}"
        session_id = request.session_id or f"sess_{uuid.uuid4().hex[:12]}"

        # 1. Determine active input text
        effective_query = (request.transcript or request.query or "").strip()
        if not effective_query:
            effective_query = "smartphone under 25000"

        logger.info(f"Processing shopper turn {turn_id} for query: '{effective_query}'")

        # 2. Extract structured ShoppingIntent
        from moolya.schemas.intent import IntentExtractionRequest

        intent_res = await intent_service.extract_intent(
            IntentExtractionRequest(query=effective_query, session_id=session_id)
        )
        intent = intent_res.intent
        intent.language = request.language
        if request.budget_max is not None:
            intent.budget_max = request.budget_max

        # 3. Query Planning
        plan = query_planner.plan_queries(query=effective_query, intent=intent)

        # 4. Multi-Provider Parallel Retrieval
        raw_offers, contacted, failed, is_demo_mode = await provider_manager.search_all(
            query=plan.search_variants[0] if plan.search_variants else effective_query,
            filters=plan.hard_filters,
        )

        retrieval_time = datetime.now(timezone.utc).isoformat()
        timestamps = {provider_id: retrieval_time for provider_id in contacted}

        # 5. Entity Resolution (Identical model clustering + strict variant isolation)
        resolved_entities = entity_resolver.resolve(raw_offers)

        # 6. Preference Ranking (Hard constraint filtering + soft preference scoring)
        ranked_products, filtered_count = ranking_engine.rank_entities(
            entities=resolved_entities,
            intent=intent,
        )

        # 7. Separate Same-Product Merchant Comparisons vs Different Model Alternatives
        same_product_comparisons: List[Dict[str, Any]] = []
        for p in ranked_products:
            if len(p.all_merchant_offers) > 1:
                # Find lowest available price
                sorted_offers = sorted(
                    p.all_merchant_offers,
                    key=lambda m: m.price_breakdown.effective_price,
                )
                same_product_comparisons.append({
                    "entity_id": p.entity_id,
                    "title": p.title,
                    "lowest_listed_price": float(sorted_offers[0].price_breakdown.effective_price),
                    "best_merchant": sorted_offers[0].provider,
                    "offers": [
                        {
                            "provider": o.provider,
                            "price": float(o.price_breakdown.effective_price),
                            "shipping": float(o.price_breakdown.shipping_cost) if o.price_breakdown.shipping_cost is not None else None,
                            "shipping_known": o.price_breakdown.shipping_known,
                            "product_url": o.product_url,
                        }
                        for o in sorted_offers
                    ],
                })

        comparison_group = ComparisonGroup(
            same_product_merchant_comparisons=same_product_comparisons,
            different_product_alternatives=ranked_products,
        )

        # 8. Grounded Explanation Generation
        explanation = ShopperTurnService._synthesize_explanation(
            ranked_products=ranked_products,
            intent=intent,
            is_demo=is_demo_mode,
        )

        # 9. Optional Gnani Voice Response Synthesis
        audio_base64 = None
        if request.request_voice:
            try:
                audio_bytes, _ = await gnani_tts_client.synthesize(
                    text=explanation,
                    language=request.language,
                )
                if audio_bytes:
                    audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
            except Exception as e:
                logger.warning(f"Voice synthesis in turn failed: {e}")

        # Check missing specifications across recommendations
        missing_info = set()
        for p in ranked_products[:3]:
            for spec in p.missing_specifications:
                missing_info.add(spec)

        provider_statuses = await provider_manager.get_all_statuses()

        return ShopperTurnResponse(
            turn_id=turn_id,
            session_id=session_id,
            original_query=effective_query,
            transcript=request.transcript,
            intent=intent,
            query_plan=plan,
            provider_availability=provider_statuses,
            total_offers_retrieved=len(raw_offers),
            filtered_out_count=filtered_count,
            is_demo_mode=is_demo_mode,
            comparison_groups=comparison_group,
            ranked_recommendations=ranked_products,
            explanation=explanation,
            retrieval_timestamps=timestamps,
            missing_information=sorted(list(missing_info)),
            audio_base64=audio_base64,
        )

    @staticmethod
    def _synthesize_explanation(
        ranked_products: List[RankedProduct],
        intent: Any,
        is_demo: bool = False,
    ) -> str:
        """Construct grounded, trustworthy explanation without fabrication."""
        if not ranked_products:
            return "Aapke budget aur requirements ke anusar koi product match nahi hua. Kripya thoda budget badhayein ya filter check karein."

        top = ranked_products[0]
        price_str = f"Rs. {int(top.best_offer.price_breakdown.effective_price)}"
        demo_note = " (Demo catalog sample)" if is_demo else ""

        reasons = "; ".join(top.match_reasons[:2]) if top.match_reasons else "Best value match in category"
        msg = f"Aapke liye sabse behtar option hai {top.brand} {top.model}{demo_note} at {price_str}. {reasons}."

        if len(top.all_merchant_offers) > 1:
            cheapest = min(top.all_merchant_offers, key=lambda o: o.price_breakdown.effective_price)
            msg += f" Iska sabse kam daam {cheapest.provider} par uplabdh hai."

        return msg


shopper_turn_service = ShopperTurnService()
