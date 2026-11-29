"""Unit tests for Gnani voice integration endpoints."""

import io
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_voice_transcribe_endpoint(async_client: AsyncClient):
    """Test POST /api/v1/voice/transcribe with sample audio file."""
    # Create fake WAV bytes (44-byte header + silence)
    sample_wav = b"RIFF" + b"\x24\x00\x00\x00" + b"WAVEfmt " + b"\x10\x00\x00\x00\x01\x00\x01\x00\x40\x1f\x00\x00\x80\x3e\x00\x00\x02\x00\x10\x00data\x00\x00\x00\x00" + (b"\x00" * 200)

    files = {"audio": ("sample_query.wav", io.BytesIO(sample_wav), "audio/wav")}
    data = {"language": "hi-IN"}

    response = await async_client.post("/api/v1/voice/transcribe", files=files, data=data)
    assert response.status_code == 200
    payload = response.json()
    assert "transcript" in payload
    assert len(payload["transcript"]) > 0
    assert payload["detected_language"] == "hi-IN"
    assert payload["filename"] == "sample_query.wav"
    assert payload["provider"] == "gnani_stt"


@pytest.mark.asyncio
async def test_voice_transcribe_rejects_empty_audio(async_client: AsyncClient):
    """Test POST /api/v1/voice/transcribe rejects empty files."""
    files = {"audio": ("empty.wav", io.BytesIO(b""), "audio/wav")}
    response = await async_client.post("/api/v1/voice/transcribe", files=files)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_voice_transcribe_rejects_unsupported_format(async_client: AsyncClient):
    """Test POST /api/v1/voice/transcribe rejects non-audio file formats."""
    files = {"audio": ("script.exe", io.BytesIO(b"\x90" * 200), "application/octet-stream")}
    response = await async_client.post("/api/v1/voice/transcribe", files=files)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_voice_speak_endpoint(async_client: AsyncClient):
    """Test POST /api/v1/voice/speak returns playable audio bytes."""
    payload = {
        "text": "Aapke budget mein OnePlus Nord CE 4 sabse behtareen phone hai.",
        "language": "hi-IN",
        "voice": "Shivani",
        "audio_format": "wav",
    }
    response = await async_client.post("/api/v1/voice/speak", json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("audio/")
    assert len(response.content) > 44  # Greater than minimal WAV header
