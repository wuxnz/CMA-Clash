# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Server-side voice: speech-to-text and text-to-speech through the configured provider (ZenMux by default).

The browser's built-in Web Speech APIs are the client-side fallback when server voice is not configured.
"""

from __future__ import annotations

import io
import re
import struct
import uuid
import wave

from fastapi import HTTPException, status

from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.providers.base import ProviderError
from classquiz.ai_tutor.providers.provider_registry import get_provider, normalize_provider_name
from classquiz.config import redis, settings as get_settings

AUDIO_FORMATS = {"wav", "mp3", "flac", "m4a", "ogg", "webm", "aac"}
# Opus/AAC speech at ~32 kbps is ~4 KB/s; allow generous headroom for higher-bitrate recorders.
BYTES_PER_SECOND_ALLOWANCE = 32_000


def voice_provider():
    s = get_settings()
    name = normalize_provider_name(s.ai_voice_provider)
    if not s.ai_voice_enabled or not name:
        return None
    try:
        provider = get_provider(name)
    except ProviderError:
        return None
    if not provider.is_configured() or not hasattr(provider, "speech"):
        return None
    return provider


def server_voice_available(cfg: RuntimeConfig) -> bool:
    return cfg.voice_enabled and voice_provider() is not None


def max_audio_bytes() -> int:
    return get_settings().ai_voice_max_seconds * BYTES_PER_SECOND_ALLOWANCE


# -- text preparation ----------------------------------------------------------------------

_CITATION = re.compile(r"\s*\[S\d{1,2}(?:\s*,\s*S\d{1,2})*\]")
_CODE_BLOCK = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE = re.compile(r"`([^`]*)`")
_LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_URL = re.compile(r"https?://\S+")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s*", re.MULTILINE)
_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+", re.MULTILINE)
_EMPHASIS = re.compile(r"(\*\*|__|\*|_|~~)(.+?)\1")
_QUOTE = re.compile(r"^\s*>\s?", re.MULTILINE)
_TABLE_RULE = re.compile(r"^\s*\|?[\s:-]+\|[\s|:-]*$", re.MULTILINE)


def speakable_text(markdown: str, max_chars: int) -> str:
    """Markdown answer → plain sentences for speech (no citation markers, URLs or symbols)."""
    text = _CODE_BLOCK.sub(" ", markdown or "")
    text = _CITATION.sub("", text)
    text = _LINK.sub(r"\1", text)
    text = _URL.sub("", text)
    text = _INLINE_CODE.sub(r"\1", text)
    text = _TABLE_RULE.sub("", text)
    text = _HEADING.sub("", text)
    text = _QUOTE.sub("", text)
    text = _BULLET.sub("", text)
    for _ in range(2):
        text = _EMPHASIS.sub(r"\2", text)
    text = text.replace("|", ", ").replace("→", " to ")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    # End list items with a pause so they aren't read as one run-on sentence.
    text = " ".join(ln if ln[-1] in ".!?:;" else ln + "." for ln in lines)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    return (cut[: end + 1] if end > max_chars // 2 else cut).strip()


# -- audio conversion ----------------------------------------------------------------------


def to_wav(audio: bytes, mime_type: str) -> tuple[bytes, str]:
    """Wrap raw PCM (``audio/L16;rate=24000`` or ``audio/pcm``) in a WAV container so browsers can play it."""
    mime = (mime_type or "").lower()
    if not (mime.startswith("audio/l16") or mime.startswith("audio/pcm") or mime == "pcm"):
        return audio, mime_type or "application/octet-stream"
    params = dict(part.strip().split("=", 1) for part in mime.split(";")[1:] if "=" in part)
    rate = int(params.get("rate", "24000"))
    channels = int(params.get("channels", "1"))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(audio[: len(audio) - (len(audio) % (2 * channels))])
    return buf.getvalue(), "audio/wav"


def wav_duration_seconds(wav_bytes: bytes) -> float:
    try:
        (rate,) = struct.unpack("<I", wav_bytes[24:28])
        (channels,) = struct.unpack("<H", wav_bytes[22:24])
        return max(0.0, (len(wav_bytes) - 44) / (rate * channels * 2))
    except struct.error:
        return 0.0


# -- limits --------------------------------------------------------------------------------


async def count_voice_request(user_id: uuid.UUID, cfg: RuntimeConfig) -> None:
    from datetime import date

    key = f"ai_tutor:usage:{user_id}:{date.today().isoformat()}:voice"
    n = await redis.incr(key)
    if n == 1:
        await redis.expire(key, 2 * 86400)
    if cfg.voice_daily_user_limit and n > cfg.voice_daily_user_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"code": "ai_voice_limit", "message": "You've reached today's voice limit. You can keep typing."},
        )


async def reserve_tts_chars(user_id: uuid.UUID, cfg: RuntimeConfig, chars: int) -> None:
    """Spoken-character budget per user per day (speech is synthesized in short chunks, so requests aren't counted)."""
    from datetime import date

    key = f"ai_tutor:usage:{user_id}:{date.today().isoformat()}:tts_chars"
    total = await redis.incrby(key, chars)
    if total == chars:
        await redis.expire(key, 2 * 86400)
    if cfg.tts_daily_chars and total > cfg.tts_daily_chars:
        await redis.decrby(key, chars)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"code": "ai_voice_limit", "message": "You've reached today's voice limit. You can keep typing."},
        )


def pcm_rate(mime_type: str) -> int:
    mime = (mime_type or "").lower()
    for part in mime.split(";")[1:]:
        key, _, value = part.strip().partition("=")
        if key == "rate" and value.isdigit():
            return int(value)
    return 24000
