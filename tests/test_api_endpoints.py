"""Integration tests for all required internal API endpoints."""

from decimal import Decimal
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(async_client: AsyncClient):
    """Test GET /health."""
    response = await async_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "active_providers" in data
    assert "gnani_configured" in data
    assert "gemini_configured" in data


@pytest.mark.asyncio
async def test_cors_allows_configured_frontend_origin_only(async_client: AsyncClient):
    """Browser API requests should be limited to configured frontend origins."""
    allowed = await async_client.options(
        "/api/v1/providers/status",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:3000"

    rejected = await async_client.options(
        "/api/v1/providers/status",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" not in rejected.headers


@pytest.mark.asyncio
async def test_providers_status_endpoint(async_client: AsyncClient):
    """Test GET /api/v1/providers/status."""
    response = await async_client.get("/api/v1/providers/status")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert any(p["provider_id"] == "demo_marketplace" for p in data)


@pytest.mark.asyncio
async def test_shopper_intent_endpoint(async_client: AsyncClient):
    """Test POST /api/v1/shopper/intent."""
    payload = {
        "query": "Mujhe 25 hazaar ke andar camera aur battery achhe wala phone chahiye, gaming bhi karta hoon.",
        "preferred_currency": "INR",
    }
    response = await async_client.post("/api/v1/shopper/intent", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "intent" in data
    intent = data["intent"]
    assert intent["category"] == "smartphone"
    assert float(intent["budget_max"]) == 25000.0
    assert "camera" in intent["priorities"]


@pytest.mark.asyncio
async def test_shopper_search_endpoint(async_client: AsyncClient):
    """Test POST /api/v1/shopper/search and GET /api/v1/shopper/search/{search_id}."""
    payload = {
        "query": "phone under 25000",
        "category": "smartphone",
    }
    response = await async_client.post("/api/v1/shopper/search", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_found"] > 0
    search_id = data["search_id"]

    # Test GET /api/v1/shopper/search/{search_id}
    get_res = await async_client.get(f"/api/v1/shopper/search/{search_id}")
    assert get_res.status_code == 200
    get_data = get_res.json()
    assert get_data["search_id"] == search_id
    assert get_data["detected_category"] == "smartphone"


@pytest.mark.asyncio
async def test_shopper_compare_and_recommendations_endpoint(async_client: AsyncClient):
    """Test POST /api/v1/shopper/compare and GET /api/v1/shopper/recommendations/{search_id}."""
    compare_payload = {
        "query": "OnePlus phone under 26000",
    }
    response = await async_client.post("/api/v1/shopper/compare", json=compare_payload)
    assert response.status_code == 200
    data = response.json()
    assert "ranked_products" in data
    assert len(data["ranked_products"]) > 0

    search_id = data["search_id"]

    # Test GET /api/v1/shopper/recommendations/{search_id}
    recs_res = await async_client.get(f"/api/v1/shopper/recommendations/{search_id}")
    assert recs_res.status_code == 200
    recs_data = recs_res.json()
    assert recs_data["total_recommendations"] > 0


@pytest.mark.asyncio
async def test_shopper_feedback_endpoint(async_client: AsyncClient):
    """Test POST /api/v1/shopper/feedback."""
    feedback_payload = {
        "search_id": "test_search_123",
        "rating": 5,
        "feedback_type": "relevant",
        "comments": "Great recommendations and accurate pricing!",
    }
    response = await async_client.post("/api/v1/shopper/feedback", json=feedback_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
