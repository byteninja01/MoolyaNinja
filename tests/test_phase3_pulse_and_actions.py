"""Unit and integration tests for Moolya Pulse, Demand Radar, and Tanu Action Bridge."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_pulse_overview_endpoint(async_client: AsyncClient):
    """Test GET /api/v1/pulse/overview."""
    response = await async_client.get("/api/v1/pulse/overview")
    assert response.status_code == 200
    data = response.json()

    assert data["total_requests"] > 0
    assert "top_categories" in data
    assert len(data["top_categories"]) > 0
    assert "budget_distribution" in data
    assert "top_product_opportunities" in data
    assert "explicit_purchase_objections" in data
    assert data["data_context"] == "aggregated_moolya_shopping_intent"
    assert data["is_demo_dataset"] is True


@pytest.mark.asyncio
async def test_pulse_overview_storefront_context_separation(async_client: AsyncClient):
    """Verify context B (connected seller storefront) is strictly separated from context A."""
    response = await async_client.get(
        "/api/v1/pulse/overview",
        params={"context": "connected_seller_storefront"},
    )
    assert response.status_code == 200
    data = response.json()

    assert data["data_context"] == "connected_seller_storefront"
    assert data["connected_storefront"] is not None
    assert "store_search_gaps" in data["connected_storefront"]


@pytest.mark.asyncio
async def test_demand_radar_insights_endpoint(async_client: AsyncClient):
    """Test GET /api/v1/pulse/insights and detail endpoint."""
    response = await async_client.get("/api/v1/pulse/insights", params={"min_threshold": 5})
    assert response.status_code == 200
    data = response.json()

    assert "insights" in data
    assert len(data["insights"]) >= 3
    insight = data["insights"][0]
    assert "id" in insight
    assert "title" in insight
    assert insight["anonymized_requests_count"] >= 5

    # Test detail endpoint GET /api/v1/pulse/insights/{id}
    detail_res = await async_client.get(f"/api/v1/pulse/insights/{insight['id']}")
    assert detail_res.status_code == 200
    detail_data = detail_res.json()
    assert detail_data["id"] == insight["id"]
    assert len(detail_data["supporting_evidence"]) > 0


@pytest.mark.asyncio
async def test_actions_list_and_export(async_client: AsyncClient):
    """Test GET /api/v1/actions and GET /api/v1/actions/{id}/export."""
    response = await async_client.get("/api/v1/actions")
    assert response.status_code == 200
    actions = response.json()
    assert len(actions) > 0

    first_action = actions[0]
    assert first_action["status"] in ["Prepared for Tanu handoff", "Approved"]

    # Test export endpoint
    export_res = await async_client.get(f"/api/v1/actions/{first_action['id']}/export")
    assert export_res.status_code == 200
    export_data = export_res.json()
    assert export_data["handoff_target"] == "Tanu AI (KartAI)"
    assert "brief" in export_data


@pytest.mark.asyncio
async def test_action_generate_and_update(async_client: AsyncClient):
    """Test POST /api/v1/actions/generate and PATCH /api/v1/actions/{id}."""
    gen_payload = {
        "insight_id": "radar-silver-earrings",
        "action_type": "sourcing_brief",
    }
    response = await async_client.post("/api/v1/actions/generate", json=gen_payload)
    assert response.status_code == 200
    action = response.json()
    assert action["source_insight_id"] == "radar-silver-earrings"
    assert action["status"] == "Prepared for Tanu handoff"
    assert action["is_approved"] is False

    # Test update & approval
    update_payload = {
        "title": "Approved Silver Sourcing Brief",
        "is_approved": True,
    }
    update_res = await async_client.patch(f"/api/v1/actions/{action['id']}", json=update_payload)
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["title"] == "Approved Silver Sourcing Brief"
    assert updated["is_approved"] is True
    assert updated["status"] == "Approved"
