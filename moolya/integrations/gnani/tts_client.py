"""Gnani Text-to-Speech (TTS) client.

Endpoint: POST https://api.vachana.ai/api/v1/tts/inference
Model: timbre-v3.0
Voice: Shivani
"""

import struct
from typing import Any, Dict, Optional, Tuple
import httpx

from moolya.core.config import settings
from moolya.core.logging import logger


class GnaniTTSClient:
    """Client for Gnani Indic Text-to-Speech service."""

    def __init__(
        self,
        api_key_id: Optional[str] = None,
        model: Optional[str] = None,
        voice: Optional[str] = None,
        endpoint: Optional[str] = None,
    ):
        self.api_key_id = api_key_id or settings.GNANI_API_KEY_ID
        self.model = model or settings.GNANI_TTS_MODEL
        self.voice = voice or settings.GNANI_TTS_VOICE
        self.endpoint = endpoint or settings.GNANI_TTS_ENDPOINT

    def is_connected(self) -> bool:
        """Check if Gnani credentials are configured."""
        return bool(self.api_key_id and len(self.api_key_id.strip()) > 5)

    def _generate_fallback_wav(self) -> bytes:
        """Generate a valid, minimal RIFF WAV header with silence for offline playback."""
        num_samples = 4000
        sample_rate = 8000
        byte_rate = sample_rate * 2
        block_align = 2
        subchunk2_size = num_samples * 2
        chunk_size = 36 + subchunk2_size

        # Standard 44-byte WAV header
        header = struct.pack(
            "<4sI4s4sIHHIIHH4sI",
            b"RIFF",
            chunk_size,
            b"WAVE",
            b"fmt ",
            16,
            1,  # PCM
            1,  # 1 channel (mono)
            sample_rate,
            byte_rate,
            block_align,
            16,  # 16 bits per sample
            b"data",
            subchunk2_size,
        )
        silence_data = b"\x00" * subchunk2_size
        return header + silence_data

    async def synthesize(
        self,
        text: str,
        language: str = "hi-IN",
        voice: Optional[str] = None,
        speed: float = 1.0,
        audio_format: str = "wav",
    ) -> Tuple[bytes, str]:
        """Convert text into speech audio bytes.

        Returns (audio_bytes, media_type).
        """
        target_voice = voice or self.voice
        media_type = f"audio/{audio_format}"

        if not self.is_connected():
            logger.info("Gnani TTS API key not configured. Returning fallback audio tone.")
            return self._generate_fallback_wav(), "audio/wav"

        headers = {
            "Content-Type": "application/json",
            "X-API-Key-ID": self.api_key_id,
        }

        # Official Gnani Timbre v3.0 audio_config specification
        payload = {
            "text": text,
            "voice": target_voice,
            "model": self.model or "timbre-v3.0",
            "language": language or "hi-IN",
            "speed": speed,
            "audio_config": {
                "sample_rate": 48000,
                "num_channels": 1,
                "sample_width": 2,
                "encoding": "linear_pcm",
                "container": audio_format or "wav",
            },
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(self.endpoint, json=payload, headers=headers)
                res.raise_for_status()
                return res.content, media_type
        except Exception as e:
            logger.warning(f"Gnani TTS request error: {e}. Falling back to clean audio tone.")
            return self._generate_fallback_wav(), "audio/wav"


gnani_tts_client = GnaniTTSClient()
