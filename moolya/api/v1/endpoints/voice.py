"""Voice endpoints for speech-to-text and text-to-speech."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, File, Form, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, Field

from moolya.core.errors import ValidationError
from moolya.integrations.gnani.stt_client import gnani_stt_client
from moolya.integrations.gnani.tts_client import gnani_tts_client

router = APIRouter(prefix="/voice", tags=["Voice Integration"])


class SpeakRequest(BaseModel):
    """Payload for text-to-speech synthesis."""

    text: str = Field(..., min_length=1, max_length=1500, description="Text to synthesize.")
    language: str = Field(default="hi-IN", description="Target language code ('hi-IN', 'en-IN').")
    voice: Optional[str] = Field(default="Shivani", description="Gnani voice profile.")
    speed: float = Field(default=1.0, ge=0.5, le=2.0, description="Speech rate multiplier.")
    audio_format: str = Field(default="wav", description="Audio container format ('wav', 'mp3').")


@router.post("/transcribe")
async def transcribe_voice(
    audio: UploadFile = File(..., description="Multipart audio file (wav, mp3, webm, ogg)."),
    language: str = Form(default="hi-IN", description="Expected Indic language code."),
) -> Dict[str, Any]:
    """Transcribe browser or microphone audio recording into text via Gnani STT."""
    audio_bytes = await audio.read()
    if not audio_bytes or len(audio_bytes) < 64:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded audio file is empty or corrupted.",
        )

    try:
        transcript, detected_lang = await gnani_stt_client.transcribe(
            filename=audio.filename or "input.wav",
            audio_bytes=audio_bytes,
            language=language,
        )
    except ValidationError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Speech transcription service error: {str(e)}",
        )

    return {
        "transcript": transcript,
        "detected_language": detected_lang,
        "filename": audio.filename,
        "size_bytes": len(audio_bytes),
        "provider": "gnani_stt",
    }


@router.post("/speak")
async def speak_text(request: SpeakRequest) -> Response:
    """Synthesize text into playable speech audio bytes via Gnani TTS."""
    try:
        audio_bytes, media_type = await gnani_tts_client.synthesize(
            text=request.text,
            language=request.language,
            voice=request.voice,
            speed=request.speed,
            audio_format=request.audio_format,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Text-to-speech synthesis failed: {str(e)}",
        )

    return Response(
        content=audio_bytes,
        media_type=media_type,
        headers={
            "Content-Disposition": f'inline; filename="response.{request.audio_format}"',
            "Cache-Control": "no-cache",
        },
    )
