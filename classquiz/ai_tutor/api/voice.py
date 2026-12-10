# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Voice endpoints: speech-to-text for the composer and text-to-speech for tutor answers."""

from __future__ import annotations

import base64
import binascii
import time
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from classquiz.ai_tutor.api.deps import require_enabled
from classquiz.ai_tutor.config import TTS_VOICES, RuntimeConfig
from classquiz.ai_tutor.providers.base import ProviderError, Usage
from classquiz.ai_tutor.services.usage_tracker import check_limits, record_usage
from classquiz.ai_tutor.services.voice import (
    count_voice_request,
    max_audio_bytes,
    pcm_rate,
    reserve_tts_chars,
    server_voice_available,
    speakable_text,
    to_wav,
    voice_provider,
)
from classquiz.auth import get_current_user
from classquiz.config import settings as get_settings
from classquiz.db.ai_models import AIConversation, AIMessage
from classquiz.db.models import User

router = APIRouter()


class TranscribeIn(BaseModel):
    audio: str = Field(min_length=16, description="Base64 audio without a data: prefix")
    format: Literal["webm", "ogg", "m4a", "mp3", "wav", "aac", "flac"] = "webm"
    language: str | None = Field(default="en", max_length=8)


class SpeakIn(BaseModel):
    """One short chunk of a reply, spoken while the rest is still being written."""

    text: str = Field(min_length=1, max_length=1200)
    # The student's chosen voice; anything outside TTS_VOICES uses the configured default.
    voice: str | None = Field(default=None, max_length=40)


class SpeechIn(BaseModel):
    message_id: uuid.UUID | None = None
    text: str | None = Field(default=None, max_length=4000)
    voice: str | None = Field(default=None, max_length=40)


def _voice_for(requested: str | None, cfg: RuntimeConfig) -> str | None:
    """The student's voice if it is one we offer, otherwise the configured default (or the model's)."""
    if requested and requested in TTS_VOICES:
        return requested
    return cfg.tts_voice or None


def _unavailable() -> HTTPException:
    return HTTPException(
        status_code=503, detail={"code": "voice_unavailable", "message": "Server voice is not configured."}
    )


def _usage(raw: dict) -> Usage:
    return Usage(
        input_tokens=int(raw.get("input_tokens") or raw.get("prompt_tokens") or 0),
        output_tokens=int(raw.get("output_tokens") or raw.get("completion_tokens") or 0),
    )


@router.get("/voice/config")
async def voice_config(cfg: RuntimeConfig = Depends(require_enabled)):
    s = get_settings()
    server = server_voice_available(cfg)
    return {
        "enabled": cfg.voice_enabled,
        "server_stt": server,
        "server_tts": server,
        "max_seconds": s.ai_voice_max_seconds,
    }


@router.post("/voice/transcribe")
async def transcribe(
    body: TranscribeIn, user: User = Depends(get_current_user), cfg: RuntimeConfig = Depends(require_enabled)
):
    provider = voice_provider() if cfg.voice_enabled else None
    if provider is None:
        raise _unavailable()
    try:
        raw_len = len(base64.b64decode(body.audio, validate=True))
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=422, detail="Audio must be base64 encoded.")
    if raw_len > max_audio_bytes():
        raise HTTPException(
            status_code=413,
            detail={"code": "audio_too_long", "message": "That recording is too long. Keep it under a minute."},
        )
    await check_limits(user.id, cfg, counts_as_message=False)
    await count_voice_request(user.id, cfg)
    s = get_settings()
    started = time.monotonic()
    try:
        result = await provider.transcribe(
            model=s.ai_stt_model, audio_b64=body.audio, audio_format=body.format, language=body.language or None
        )
    except ProviderError as exc:
        await record_usage(
            user_id=user.id,
            provider=provider.name,
            model=s.ai_stt_model,
            usage=Usage(),
            purpose="stt",
            latency_ms=int((time.monotonic() - started) * 1000),
            status_text="error",
            error=str(exc),
        )
        raise HTTPException(
            status_code=503, detail={"code": "voice_failed", "message": "Couldn't transcribe that. Try again."}
        )
    await record_usage(
        user_id=user.id,
        provider=provider.name,
        model=s.ai_stt_model,
        usage=_usage(result["usage"]),
        purpose="stt",
        latency_ms=int((time.monotonic() - started) * 1000),
    )
    return {"text": result["text"][:4000]}


@router.post("/voice/speech")
async def speech(body: SpeechIn, user: User = Depends(get_current_user), cfg: RuntimeConfig = Depends(require_enabled)):
    provider = voice_provider() if cfg.voice_enabled else None
    if provider is None:
        raise _unavailable()
    s = get_settings()
    if body.message_id is not None:
        message = await AIMessage.objects.select_related("conversation").get_or_none(
            id=body.message_id, role="assistant"
        )
        conv: AIConversation | None = message.conversation if message else None
        if message is None or conv is None or conv.user_id != user.id:
            raise HTTPException(status_code=404, detail="message not found")
        source = message.content
    elif body.text:
        source = body.text
    else:
        raise HTTPException(status_code=422, detail="Provide message_id or text.")
    text = speakable_text(source, s.ai_tts_max_chars)
    if not text:
        raise HTTPException(status_code=422, detail="Nothing to read aloud.")
    await check_limits(user.id, cfg, counts_as_message=False)
    await count_voice_request(user.id, cfg)
    started = time.monotonic()
    try:
        try:
            voice = _voice_for(body.voice, cfg)
            audio, mime, usage = await provider.speech(model=s.ai_tts_model, text=text, voice=voice)
        except ProviderError as exc:
            # An unknown voice id shouldn't silence the tutor: retry once with the model's default voice.
            if exc.status != 400 or not voice:
                raise
            audio, mime, usage = await provider.speech(model=s.ai_tts_model, text=text, voice=None)
    except ProviderError as exc:
        await record_usage(
            user_id=user.id,
            provider=provider.name,
            model=s.ai_tts_model,
            usage=Usage(),
            purpose="tts",
            latency_ms=int((time.monotonic() - started) * 1000),
            status_text="error",
            error=str(exc),
        )
        raise HTTPException(
            status_code=503, detail={"code": "voice_failed", "message": "Couldn't generate speech right now."}
        )
    await record_usage(
        user_id=user.id,
        provider=provider.name,
        model=s.ai_tts_model,
        usage=_usage(usage),
        purpose="tts",
        latency_ms=int((time.monotonic() - started) * 1000),
    )
    data, media_type = to_wav(audio, mime)
    return Response(content=data, media_type=media_type, headers={"Cache-Control": "private, max-age=3600"})


@router.post("/voice/speak")
async def speak_stream(
    body: SpeakIn, user: User = Depends(get_current_user), cfg: RuntimeConfig = Depends(require_enabled)
):
    """Stream raw speech audio for a text chunk as it is synthesized.

    Responds with 16-bit little-endian mono PCM (`X-Audio-Format: pcm_s16le`, `X-Sample-Rate`). The first
    audio is fetched before responding, so provider errors still return a proper status code.
    """
    provider = voice_provider() if cfg.voice_enabled else None
    if provider is None:
        raise _unavailable()
    s = get_settings()
    text = speakable_text(body.text, s.ai_tts_max_chars)
    if not text:
        return Response(status_code=204)
    await check_limits(user.id, cfg, counts_as_message=False)
    await reserve_tts_chars(user.id, cfg, len(text))
    started = time.monotonic()

    async def open_stream(voice: str | None):
        stream = provider.speech_stream(model=s.ai_tts_model, text=text, voice=voice)
        first = await stream.__anext__()
        return stream, first

    try:
        try:
            voice = _voice_for(body.voice, cfg)
            stream, first = await open_stream(voice)
        except ProviderError as exc:
            if exc.status != 400 or not voice:
                raise
            stream, first = await open_stream(None)  # unknown voice id: use the model's default voice
    except (ProviderError, StopAsyncIteration) as exc:
        await record_usage(
            user_id=user.id,
            provider=provider.name,
            model=s.ai_tts_model,
            usage=Usage(),
            purpose="tts",
            latency_ms=int((time.monotonic() - started) * 1000),
            status_text="error",
            error=str(exc),
        )
        raise HTTPException(
            status_code=503, detail={"code": "voice_failed", "message": "Couldn't generate speech right now."}
        )
    first_ms = int((time.monotonic() - started) * 1000)
    rate = pcm_rate(first[1])

    async def body_iter():
        usage_raw: dict = {}
        status_text, error = "ok", None
        carry = b""  # keep samples aligned to 2 bytes across chunks
        try:
            chunk = first
            while True:
                audio, _mime, usage = chunk
                if usage:
                    usage_raw = usage
                if audio:
                    data = carry + audio
                    cut = len(data) - (len(data) % 2)
                    carry = data[cut:]
                    if cut:
                        yield data[:cut]
                try:
                    chunk = await stream.__anext__()
                except StopAsyncIteration:
                    break
        except ProviderError as exc:
            status_text, error = "error", str(exc)
        finally:
            await record_usage(
                user_id=user.id,
                provider=provider.name,
                model=s.ai_tts_model,
                usage=_usage(usage_raw),
                purpose="tts",
                latency_ms=int((time.monotonic() - started) * 1000),
                first_token_ms=first_ms,
                status_text=status_text,
                error=error,
            )

    return StreamingResponse(
        body_iter(),
        media_type="application/octet-stream",
        headers={
            "X-Audio-Format": "pcm_s16le",
            "X-Sample-Rate": str(rate),
            "Cache-Control": "no-store",
            "X-Accel-Buffering": "no",
        },
    )
