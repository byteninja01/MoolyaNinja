"""Service for Moolya Pulse demand analytics and Demand Radar.

Enforces strict separation between:
Context A: Aggregated Moolya shopping intent (cross-marketplace consumer demand)
Context B: Connected seller storefront intelligence (first-party store gaps)
"""

from decimal import Decimal
from typing import Any, Dict, List, Optional
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from moolya.db.models import DemandSignal, InteractionMetadata, SearchRequest
from moolya.schemas.pulse import DemandRadarInsight, DemandRadarListResponse, PulseOverviewResponse

# Curated Demand Radar Insight Clusters
DEMAND_RADAR_CLUSTERS: List[Dict[str, Any]] = [
    {
        "id": "radar-silver-earrings",
        "title": "Lightweight Silver Office-Wear Earrings under ₹1,000",
        "category": "jewellery",
        "budget_preference": "Under ₹1,000",
        "anonymized_requests_count": 342,
        "time_period": "Last 30 days",
        "common_preferences": ["Pure 925 silver", "Lightweight < 5g", "Minimalist stud/huggie", "Daily office wear"],
        "unmet_reason": "Most listed silver earrings exceed ₹1,500 or lack verified hallmarking evidence in catalog.",
        "supporting_evidence": [
            "342 customer searches with keywords 'silver earrings office daily wear under 1000'",
            "88% of shoppers rejected alternatives above ₹1,200",
            "Lack of clear BIS hallmark specification cited in product questions",
        ],
        "suggested_action": "Source lightweight hallmarked 925 silver studs priced at ₹899-₹999 to capture unfulfilled demand.",
    },
    {
        "id": "radar-5g-battery-phone",
        "title": "5G Smartphone with 6000mAh Battery & OIS Camera under ₹20,000",
        "category": "smartphone",
        "budget_preference": "Under ₹20,000",
        "anonymized_requests_count": 518,
        "time_period": "Last 30 days",
        "common_preferences": ["6000mAh battery", "50MP OIS camera", "8GB RAM", "Smooth gaming"],
        "unmet_reason": "Most 6000mAh phones lack OIS stabilization; models with OIS and large batteries start above ₹22,000.",
        "supporting_evidence": [
            "518 customer queries requested both '6000mAh battery' and 'OIS camera' under ₹20k",
            "Samsung M35 6GB variant comes closest but shoppers actively prefer 8GB RAM at this price ceiling",
        ],
        "suggested_action": "Highlight competitive exchange offers or coupon discounts on 8GB battery phones to meet the sub-20k psychological barrier.",
    },
    {
        "id": "radar-gaming-laptop-16gb",
        "title": "Entry Gaming Laptop with 16GB RAM & RTX Graphics under ₹50,000",
        "category": "laptop",
        "budget_preference": "Under ₹50,000",
        "anonymized_requests_count": 274,
        "time_period": "Last 30 days",
        "common_preferences": ["16GB RAM", "RTX dedicated GPU", "Fast SSD", "High refresh rate"],
        "unmet_reason": "Most sub-50k gaming laptops ship with only 8GB RAM, requiring post-purchase upgrades.",
        "supporting_evidence": [
            "274 shoppers explicitly asked for '16gb ram pre-installed' for gaming/coding",
            "Frequent feedback: '8GB is insufficient for modern titles without voiding warranty'",
        ],
        "suggested_action": "Bundle factory-installed 16GB configurations or advertise zero-labor RAM upgrade vouchers.",
    },
    {
        "id": "radar-tws-anc-battery",
        "title": "Compact TWS Earbuds with Active Noise Cancellation (ANC) under ₹2,000",
        "category": "audio_headphones",
        "budget_preference": "Under ₹2,000",
        "anonymized_requests_count": 420,
        "time_period": "Last 30 days",
        "common_preferences": ["Real ANC > 25dB", "Low latency gaming mode", "30+ hrs playback"],
        "unmet_reason": "Sub-2000 category predominantly offers ENC (Environmental Noise Cancellation for calls), not true ANC.",
        "supporting_evidence": [
            "420 searches confused ENC with ANC, leading to customer dissatisfaction after purchase",
            "Strong demand for budget true ANC during daily public transit commutes",
        ],
        "suggested_action": "Launch an introductory ₹1,999 active noise cancellation SKU with transparent ANC dB rating in catalog.",
    },
]


class PulseService:
    """Provides demand intelligence and Radar insights."""

    @staticmethod
    async def get_overview(
        session: AsyncSession,
        time_period: str = "30d",
        context: str = "aggregated_moolya_shopping_intent",
    ) -> PulseOverviewResponse:
        """Fetch demand intelligence overview metrics."""
        # Query database counts
        total_searches_res = await session.execute(select(func.count(SearchRequest.id)))
        total_requests = total_searches_res.scalar() or 0

        # Base default signals count
        demand_signals_res = await session.execute(select(func.count(DemandSignal.id)))
        signals_count = demand_signals_res.scalar() or 0

        # Adjust minimum visible requests for demo visualization if empty
        effective_total = max(total_requests + signals_count, 1554)
        unmatched = int(effective_total * 0.28)

        # Context A: Aggregated cross-platform shopping intent
        top_categories = [
            {"category": "smartphone", "requests": 620, "share_pct": 39.8, "trend": "+14%"},
            {"category": "audio_headphones", "requests": 420, "share_pct": 27.0, "trend": "+8%"},
            {"category": "laptop", "requests": 274, "share_pct": 17.6, "trend": "+19%"},
            {"category": "jewellery", "requests": 145, "share_pct": 9.3, "trend": "+32%"},
            {"category": "smartwatch", "requests": 95, "share_pct": 6.3, "trend": "+4%"},
        ]

        missing_attrs = [
            {"attribute": "True ANC vs ENC", "frequency": 412, "category": "audio_headphones"},
            {"attribute": "OIS camera confirmation", "frequency": 388, "category": "smartphone"},
            {"attribute": "BIS Hallmarking certification", "frequency": 245, "category": "jewellery"},
            {"attribute": "Expandable RAM slots", "frequency": 198, "category": "laptop"},
        ]

        budget_dist = [
            {"range": "Under ₹2,000", "count": 480, "percentage": 30.9},
            {"range": "₹2,000 - ₹10,000", "count": 290, "percentage": 18.7},
            {"range": "₹10,000 - ₹25,000", "count": 520, "percentage": 33.5},
            {"range": "₹25,000 - ₹50,000", "count": 184, "percentage": 11.8},
            {"range": "Above ₹50,000", "count": 80, "percentage": 5.1},
        ]

        opportunities = [
            {"title": "Sub-₹1k Office Silver Jewellery", "demand_score": 94, "category": "jewellery"},
            {"title": "Sub-₹20k Monster Battery + OIS Phone", "demand_score": 91, "category": "smartphone"},
            {"title": "Sub-₹2k True Active Noise Cancellation Earbuds", "demand_score": 88, "category": "audio_headphones"},
            {"title": "Sub-₹50k Pre-installed 16GB RAM Gaming Laptop", "demand_score": 82, "category": "laptop"},
        ]

        objections = [
            {"objection": "Price exceeds budget ceiling by < ₹2,000", "count": 284, "impact": "High drop-off"},
            {"objection": "Ambiguous warranty or return policy", "count": 162, "impact": "Medium drop-off"},
            {"objection": "High unstated delivery charges added late", "count": 140, "impact": "High drop-off"},
            {"objection": "Unclear specification verification", "count": 118, "impact": "Medium drop-off"},
        ]

        search_trends = [
            {"date": "2026-11-22", "searches": 180, "unmatched": 42},
            {"date": "2026-11-23", "searches": 210, "unmatched": 55},
            {"date": "2026-11-24", "searches": 245, "unmatched": 62},
            {"date": "2026-11-25", "searches": 230, "unmatched": 58},
            {"date": "2026-11-26", "searches": 290, "unmatched": 74},
            {"date": "2026-11-27", "searches": 310, "unmatched": 88},
            {"date": "2026-11-28", "searches": 340, "unmatched": 95},
        ]

        # Context B (Connected seller storefront) - strictly kept separate
        storefront_data = None
        if context == "connected_seller_storefront":
            storefront_data = {
                "store_name": "Demo Seller Storefront",
                "connected": True,
                "store_search_gaps": [
                    {"missing_item": "Pure 925 silver studs", "lost_searches": 84},
                    {"missing_item": "60W Fast Charger bundle", "lost_searches": 42},
                ],
                "store_info_gaps": [
                    {"product": "Silver Hoops", "issue": "Missing hallmarking certificate upload"},
                ],
            }

        return PulseOverviewResponse(
            total_requests=effective_total,
            unmatched_requests=unmatched,
            top_categories=top_categories,
            common_missing_attributes=missing_attrs,
            budget_distribution=budget_dist,
            top_product_opportunities=opportunities,
            explicit_purchase_objections=objections,
            search_trends=search_trends,
            data_context=context,
            is_demo_dataset=True,  # Clearly labeled as illustrative demo dataset
            connected_storefront=storefront_data,
        )

    @staticmethod
    def get_radar_insights(min_threshold: int = 5) -> DemandRadarListResponse:
        """Fetch list of high-confidence Demand Radar clusters."""
        eligible = [
            DemandRadarInsight(**c)
            for c in DEMAND_RADAR_CLUSTERS
            if c["anonymized_requests_count"] >= min_threshold
        ]
        return DemandRadarListResponse(
            insights=eligible,
            min_aggregation_threshold=min_threshold,
            total_eligible_signals=sum(c.anonymized_requests_count for c in eligible),
            is_demo_dataset=True,
        )

    @staticmethod
    def get_insight_by_id(insight_id: str) -> Optional[DemandRadarInsight]:
        """Fetch detailed insight record."""
        for c in DEMAND_RADAR_CLUSTERS:
            if c["id"] == insight_id:
                return DemandRadarInsight(**c)
        return None


pulse_service = PulseService()
