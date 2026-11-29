"""Endpoints for Tanu Action Bridge briefs and handoff."""

from typing import Any, Dict, List
from fastapi import APIRouter, HTTPException, status

from moolya.core.errors import ResourceNotFoundError
from moolya.schemas.action import ActionBriefSchema, ActionGenerateRequest, ActionUpdateRequest
from moolya.services.action_service import action_service

router = APIRouter(prefix="/actions", tags=["Tanu Action Bridge"])


@router.get("", response_model=List[ActionBriefSchema])
async def list_action_briefs() -> List[ActionBriefSchema]:
    """List all structured action briefs prepared for Tanu handoff."""
    return action_service.list_actions()


@router.post("/generate", response_model=ActionBriefSchema)
async def generate_action_brief(request: ActionGenerateRequest) -> ActionBriefSchema:
    """Generate a structured action brief from a Demand Radar insight."""
    try:
        return action_service.generate_action(request)
    except ResourceNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{action_id}", response_model=ActionBriefSchema)
async def get_action_brief(action_id: str) -> ActionBriefSchema:
    """Fetch specific action brief."""
    try:
        return action_service.get_action(action_id)
    except ResourceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Action brief '{action_id}' not found.",
        )


@router.patch("/{action_id}", response_model=ActionBriefSchema)
async def update_action_brief(action_id: str, updates: ActionUpdateRequest) -> ActionBriefSchema:
    """Edit content or mark approval status on an action brief."""
    try:
        return action_service.update_action(action_id, updates)
    except ResourceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Action brief '{action_id}' not found.",
        )


@router.get("/{action_id}/export")
async def export_action_brief_json(action_id: str) -> Dict[str, Any]:
    """Export action brief formatted for Tanu AI handoff."""
    try:
        return action_service.export_action_json(action_id)
    except ResourceNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Action brief '{action_id}' not found.",
        )
