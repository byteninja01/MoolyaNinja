"""Comprehensive API and environment check script for Moolya AI."""

import asyncio
import os
import sys

# Ensure repository root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import httpx
from moolya.core.config import settings

async def test_database():
    print("\n--- [1] DATABASE CHECK ---")
    try:
        from moolya.db.session import engine
        from sqlalchemy import text
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            row = result.scalar()
            print(f"✅ Database connected successfully! (SELECT 1 -> {row})")
            print(f"   Database URL: {settings.DATABASE_URL}")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")

async def test_gemini():
    print("\n--- [2] GOOGLE GEMINI API CHECK ---")
    key = settings.GEMINI_API_KEY
    model = settings.GEMINI_MODEL
    print(f"   Model: {model}")
    print(f"   Key configured: {'Yes' if key else 'No'}")
    if not key:
        print("❌ GEMINI_API_KEY is not configured.")
        return

    try:
        from google import genai
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=model,
            contents="Hello! Respond with the word 'OK' if you can read this.",
        )
        print(f"✅ Gemini API is WORKING! Response: {response.text.strip()}")
    except Exception as e:
        print(f"❌ Gemini API call failed: {e}")

async def test_serpapi():
    print("\n--- [3] SERPAPI (GOOGLE SHOPPING) CHECK ---")
    key = settings.SERPAPI_API_KEY
    print(f"   Key configured: {'Yes' if key else 'No'}")
    if not key:
        print("❌ SERPAPI_API_KEY is not configured.")
        return

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                "https://serpapi.com/search.json",
                params={
                    "engine": "google_shopping",
                    "q": "samsung phone",
                    "gl": "in",
                    "hl": "en",
                    "api_key": key,
                },
            )
            data = resp.json()
            if resp.status_code == 200:
                results_count = len(data.get("shopping_results", []))
                print(f"✅ SerpApi is WORKING! (HTTP {resp.status_code})")
                print(f"   Retrieved {results_count} live Google Shopping items from India.")
            else:
                print(f"❌ SerpApi error HTTP {resp.status_code}: {data.get('error', resp.text)}")
    except Exception as e:
        print(f"❌ SerpApi request failed: {e}")

async def test_gnani():
    print("\n--- [4] GNANI VOICE SERVICES CHECK ---")
    key_id = settings.GNANI_API_KEY_ID
    print(f"   STT Endpoint: {settings.GNANI_STT_ENDPOINT}")
    print(f"   TTS Endpoint: {settings.GNANI_TTS_ENDPOINT}")
    print(f"   Key ID configured: {'Yes' if key_id else 'No'}")
    if not key_id:
        print("❌ GNANI_API_KEY_ID is not configured.")
        return

    # Test TTS
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            headers = {
                "X-API-Key-ID": key_id,
                "Content-Type": "application/json",
            }
            payload = {
                "text": "नमस्ते, मूल्य एआई में आपका स्वागत है।",
                "language": "hi-IN",
                "voice": "Shivani",
                "model": "timbre-v3.0",
                "audio_format": "wav",
            }
            resp = await client.post(
                settings.GNANI_TTS_ENDPOINT,
                headers=headers,
                json=payload,
            )
            if resp.status_code == 200:
                print(f"✅ Gnani TTS is WORKING! (HTTP {resp.status_code}, received {len(resp.content)} bytes audio)")
            else:
                print(f"⚠️ Gnani TTS returned HTTP {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        print(f"❌ Gnani TTS probe failed: {e}")

async def test_marketplace_adapters():
    print("\n--- [5] MARKETPLACE ADAPTERS STATUS ---")
    from moolya.integrations.providers import (
        AmazonProvider,
        FlipkartProvider,
        MeeshoProvider,
        SerpApiProvider,
    )
    providers = [
        SerpApiProvider(),
        AmazonProvider(),
        FlipkartProvider(),
        MeeshoProvider(),
    ]
    for p in providers:
        status = await p.get_provider_status()
        prov_name = status.get("provider_name", p.display_name)
        st = status.get("status", "unknown")
        live = status.get("live_mode", False)
        cb = status.get("circuit_breaker_open", False)
        print(f"   • {prov_name.capitalize():<16}: status={str(st):<12} live_mode={str(live):<6} circuit_open={cb}")

async def main():
    print("=" * 60)
    print("      MOOLYA AI — ENVIRONMENT & API HEALTH VERIFICATION      ")
    print("=" * 60)
    await test_database()
    await test_gemini()
    await test_serpapi()
    await test_gnani()
    await test_marketplace_adapters()
    print("\n" + "=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
