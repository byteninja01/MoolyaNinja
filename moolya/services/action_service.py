"""Service for Tanu Action Bridge.

Prepares structured action briefs from Demand Radar insights for handoff to Tanu (KartAI).
Allows review, editing, seller approval, and structured JSON export.

Important Guardrail:
Does not claim live Tanu execution or external campaign publishing unless an authorized
KartAI API is configured. Displays: "Prepared for Tanu handoff".
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from moolya.core.errors import ResourceNotFoundError
from moolya.schemas.action import ActionBriefSchema, ActionGenerateRequest, ActionUpdateRequest
from moolya.services.pulse_service import pulse_service

# Pre-populated structured action briefs
STORED_ACTIONS: List[Dict[str, Any]] = [
    {
        "id": "act-silver-office-001",
        "source_insight_id": "radar-silver-earrings",
        "action_type": "product_opportunity",
        "title": "Launch Sub-₹1,000 Hallmarked Silver Office-Wear Studs",
        "objective": "Capture 340+ monthly unfulfilled searches for lightweight daily-wear silver earrings under ₹1,000.",
        "evidence": [
            "342 customer searches with keywords 'silver earrings office daily wear under 1000'",
            "88% of shoppers rejected alternatives above ₹1,200",
            "Lack of clear BIS hallmark specification cited in product questions",
        ],
        "recommended_action": "Source minimalist 925 sterling silver geometric studs with certified BIS laser hallmarking. Price at introductory ₹899 (MRP ₹1,499). Highlight 'Anti-tarnish daily wear' in title.",
        "relevant_products": ["Pure 925 Silver Minimalist Studs", "Silver Huggie Hoops (Lightweight)"],
        "content_payload": {
            "target_price_inr": 899,
            "target_mrp_inr": 1499,
            "suggested_title": "Pure 925 Sterling Silver Minimalist Stud Earrings for Women (BIS Hallmarked, Daily Office Wear)",
            "key_specifications": {
                "metal": "925 Sterling Silver",
                "weight": "2.4 grams",
                "plating": "Rhodium Anti-Tarnish",
                "certification": "BIS Hallmarked",
            },
            "ad_copy": "Daily elegance without the luxury markup. Real 925 hallmarked silver, lightweight comfort for 9-to-5, under ₹1,000.",
        },
        "seller_approval_required": True,
        "is_approved": False,
        "status": "Prepared for Tanu handoff",
        "created_at": "2026-11-28T09:30:00Z",
    },
    {
        "id": "act-battery-phone-002",
        "source_insight_id": "radar-5g-battery-phone",
        "action_type": "marketing_campaign",
        "title": "Sub-₹20k Monster Battery + OIS Promotion Campaign",
        "objective": "Address high drop-off on sub-20k smartphones caused by lack of OIS in budget 6000mAh models.",
        "evidence": [
            "518 customer queries requested both '6000mAh battery' and 'OIS camera' under ₹20k",
            "Samsung M35 6GB variant comes closest but shoppers actively prefer 8GB RAM at this price ceiling",
        ],
        "recommended_action": "Run an instant bank discount promotion (₹1,500 off on ICICI/HDFC cards) on Samsung Galaxy M35 8GB to bring effective checkout price to ₹19,999.",
        "relevant_products": ["Samsung Galaxy M35 5G (8GB/128GB)", "OnePlus Nord CE 4 5G"],
        "content_payload": {
            "campaign_name": "No Compromise 6000mAh + OIS Fest",
            "target_effective_price": 19999,
            "discount_mechanism": "Instant Bank Discount",
            "creative_headline": "6000mAh Power Meets OIS Clarity — Now Under ₹20,000",
        },
        "seller_approval_required": True,
        "is_approved": True,
        "status": "Approved",
        "created_at": "2026-11-28T10:15:00Z",
    },
]


class ActionService:
    """Manages Tanu Action Bridge operations."""

    @staticmethod
    def list_actions() -> List[ActionBriefSchema]:
        """List all prepared action briefs."""
        return [ActionBriefSchema(**a) for a in STORED_ACTIONS]

    @staticmethod
    def get_action(action_id: str) -> ActionBriefSchema:
        """Fetch single action brief."""
        for a in STORED_ACTIONS:
            if a["id"] == action_id:
                return ActionBriefSchema(**a)
        raise ResourceNotFoundError("ActionBrief", action_id)

    @staticmethod
    def generate_action(request: ActionGenerateRequest) -> ActionBriefSchema:
        """Generate structured action brief from a Demand Radar insight."""
        insight = pulse_service.get_insight_by_id(request.insight_id)
        if not insight:
            raise ResourceNotFoundError("DemandRadarInsight", request.insight_id)

        action_id = f"act-{uuid.uuid4().hex[:8]}"
        now_iso = datetime.now(timezone.utc).isoformat()

        # Build grounded brief from insight evidence
        action_dict = {
            "id": action_id,
            "source_insight_id": insight.id,
            "action_type": request.action_type or "product_opportunity",
            "title": f"Action Plan: {insight.title}",
            "objective": f"Address {insight.anonymized_requests_count} unfulfilled customer signals in category '{insight.category}' ({insight.time_period}).",
            "evidence": insight.supporting_evidence,
            "recommended_action": insight.suggested_action,
            "relevant_products": [insight.title],
            "content_payload": {
                "category": insight.category,
                "target_budget": insight.budget_preference,
                "priority_features": insight.common_preferences,
                "gap_addressed": insight.unmet_reason,
            },
            "seller_approval_required": True,
            "is_approved": False,
            "status": "Prepared for Tanu handoff",
            "created_at": now_iso,
        }

        STORED_ACTIONS.insert(0, action_dict)
        return ActionBriefSchema(**action_dict)

    @staticmethod
    def update_action(action_id: str, updates: ActionUpdateRequest) -> ActionBriefSchema:
        """Update or approve action brief."""
        for a in STORED_ACTIONS:
            if a["id"] == action_id:
                if updates.title is not None:
                    a["title"] = updates.title
                if updates.recommended_action is not None:
                    a["recommended_action"] = updates.recommended_action
                if updates.is_approved is not None:
                    a["is_approved"] = updates.is_approved
                    a["status"] = "Approved" if updates.is_approved else "Prepared for Tanu handoff"
                if updates.status is not None:
                    a["status"] = updates.status
                return ActionBriefSchema(**a)
        raise ResourceNotFoundError("ActionBrief", action_id)

    @staticmethod
    def export_action_json(action_id: str) -> Dict[str, Any]:
        """Export action brief in Tanu-compatible handoff format."""
        action = ActionService.get_action(action_id)
        return {
            "version": "1.0",
            "moolya_source": "Moolya AI Demand Radar",
            "handoff_target": "Tanu AI (KartAI)",
            "handoff_status": action.status,
            "export_timestamp": datetime.now(timezone.utc).isoformat(),
            "brief": action.model_dump(),
        }


action_service = ActionService()
