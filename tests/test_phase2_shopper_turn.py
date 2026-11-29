"""Integration tests for Shopper Turn and Safe Redirect endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_shopper_turn_text_journey(async_client: AsyncClient):
    """Test full unified turn with text input."""
    turn_request = {
        "query": "Mujhe 25 hazaar ke andar camera aur battery achhe wala phone chahiye, gaming bhi karta hoon.",
        "language": "hinglish",
        "budget_max": 20000,
        "request_voice": False,
    }

    response = await async_client.post("/api/v1/shopper/turn", json=turn_request)
    assert response.status_code == 200
    data = response.json()

    assert "turn_id" in data
    assert "intent" in data
    assert data["intent"]["category"] == "smartphone"
    assert float(data["intent"]["budget_max"]) == 20000.0
    assert data["intent"]["language"] == "hinglish"

    assert "query_plan" in data
    assert len(data["query_plan"]["search_variants"]) >= 1

    assert "comparison_groups" in data
    groups = data["comparison_groups"]
    assert "different_product_alternatives" in groups
    assert "same_product_merchant_comparisons" in groups

    assert "explanation" in data
    assert len(data["explanation"]) > 0

    assert "provider_availability" in data
    assert len(data["provider_availability"]) > 0


@pytest.mark.asyncio
async def test_shopper_turn_with_voice_requested(async_client: AsyncClient):
    """Test full unified turn with request_voice=True returns audio_base64."""
    turn_request = {
        "query": "OnePlus phone under 26000",
        "language": "hi-IN",
        "request_voice": True,
    }

    response = await async_client.post("/api/v1/shopper/turn", json=turn_request)
    assert response.status_code == 200
    data = response.json()

    assert data["audio_base64"] is not None
    assert len(data["audio_base64"]) > 50


@pytest.mark.asyncio
async def test_safe_merchant_redirect_allowed_domain(async_client: AsyncClient):
    """Verify safe redirect permits validated merchant URLs and returns HTTP 307."""
    valid_merchant_url = "https://www.amazon.in/dp/B0CZDLT2S3?tag=moolya-demo-21"
    res = await async_client.get(
        "/api/v1/shopper/redirect",
        params={
            "url": valid_merchant_url,
            "provider": "amazon_in",
            "entity_id": "ent_test_123",
        },
        follow_redirects=False,
    )

    assert res.status_code == 307
    assert res.headers["location"] == valid_merchant_url


@pytest.mark.asyncio
async def test_safe_merchant_redirect_blocks_untrusted_domain(async_client: AsyncClient):
    """Verify open-redirect attack is blocked with HTTP 400."""
    malicious_url = "https://evil-phishing-site.example.com/steal-creds"
    res = await async_client.get(
        "/api/v1/shopper/redirect",
        params={"url": malicious_url},
        follow_redirects=False,
    )

    assert res.status_code == 400
    data = res.json()
    assert "Untrusted redirect destination" in data["detail"]
