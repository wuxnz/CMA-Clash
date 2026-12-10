# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""AI tutor configuration.

Static values and credentials come from the existing ``Settings`` (environment).
Admins can override non-secret values at runtime; overrides live in Redis under
``ai_tutor:config`` so no extra table or service is needed.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict, dataclass, field, fields
from typing import Any

from classquiz.config import redis, settings as get_settings

LOGGER = logging.getLogger(__name__)

RUNTIME_CONFIG_KEY = "ai_tutor:config"
_CACHE_TTL_SEC = 5.0

DEFAULT_EXTERNAL_SOURCES = ["medlineplus", "ncbi_bookshelf"]


# Qwen-Audio 3.1 system voices with an American accent (case-sensitive ids). Students may pick one;
# anything else falls back to the configured default.
TTS_VOICES: tuple[str, ...] = (
    "Abby_v3.1",
    "Annie_v3.1",
    "Ava_v3.1",
    "Beth_v3.1",
    "Betty_v3.1",
    "Cally_v3.1",
    "Cindy_v3.1",
    "Donna_v3.1",
    "Andy_v3.1",
    "Brian_v3.1",
    "David_v3.1",
)


@dataclass
class RuntimeConfig:
    enabled: bool
    default_provider: str
    default_model: str
    secondary_provider: str | None
    secondary_model: str | None
    multimodal_provider: str | None
    multimodal_model: str | None
    temperature: float
    max_output_tokens: int
    streaming_enabled: bool
    max_tool_iterations: int
    daily_user_limit: int
    max_concurrent_requests: int
    per_minute_user_limit: int
    daily_user_spend_limit_usd: float
    retrieval_enabled: bool
    external_search_enabled: bool
    mcp_enabled: bool
    practice_xp_enabled: bool
    practice_xp_per_session: int
    practice_xp_daily_sessions: int
    approved_external_sources: list[str] = field(default_factory=lambda: list(DEFAULT_EXTERNAL_SOURCES))
    # Allow limited hints (never answers) while a live/battle question is open.
    live_hints_enabled: bool = True
    voice_enabled: bool = True
    tts_voice: str = "Cindy_v3.1"
    voice_daily_user_limit: int = 300
    tts_daily_chars: int = 60_000


# Fields an admin may change at runtime. Credentials and endpoints are deliberately absent.
EDITABLE_FIELDS = {f.name for f in fields(RuntimeConfig)}


def _from_settings() -> RuntimeConfig:
    s = get_settings()
    return RuntimeConfig(
        enabled=s.ai_tutor_enabled,
        default_provider=s.ai_default_provider,
        default_model=s.ai_default_model,
        secondary_provider=s.ai_secondary_provider,
        secondary_model=s.ai_secondary_model,
        multimodal_provider=s.ai_multimodal_provider,
        multimodal_model=s.ai_multimodal_model,
        temperature=s.ai_temperature,
        max_output_tokens=s.ai_max_output_tokens,
        streaming_enabled=s.ai_streaming_enabled,
        max_tool_iterations=s.ai_max_tool_iterations,
        daily_user_limit=s.ai_daily_user_limit,
        max_concurrent_requests=s.ai_max_concurrent_requests,
        per_minute_user_limit=s.ai_per_minute_user_limit,
        daily_user_spend_limit_usd=s.ai_daily_user_spend_limit_usd,
        retrieval_enabled=s.ai_retrieval_enabled,
        external_search_enabled=s.ai_external_search_enabled,
        mcp_enabled=s.ai_mcp_enabled,
        practice_xp_enabled=s.ai_practice_xp_enabled,
        practice_xp_per_session=s.ai_practice_xp_per_session,
        practice_xp_daily_sessions=s.ai_practice_xp_daily_sessions,
        voice_enabled=s.ai_voice_enabled,
        tts_voice=s.ai_tts_voice,
        voice_daily_user_limit=s.ai_voice_daily_user_limit,
        tts_daily_chars=s.ai_tts_daily_chars,
    )


_cache: tuple[float, RuntimeConfig] | None = None


def _coerce(name: str, value: Any, current: Any) -> Any:
    if value is None:
        return None
    if isinstance(current, bool):
        if isinstance(value, str):
            return value.strip().lower() in ("1", "true", "yes", "on")
        return bool(value)
    if isinstance(current, int) and not isinstance(current, bool):
        return int(value)
    if isinstance(current, float):
        return float(value)
    if isinstance(current, list):
        if isinstance(value, str):
            return [v.strip() for v in value.split(",") if v.strip()]
        return [str(v) for v in value]
    return str(value)


def apply_overrides(base: RuntimeConfig, overrides: dict[str, Any]) -> RuntimeConfig:
    data = asdict(base)
    for key, value in overrides.items():
        if key not in EDITABLE_FIELDS:
            continue
        try:
            data[key] = _coerce(key, value, data[key])
        except (TypeError, ValueError):
            LOGGER.warning("Ignoring invalid AI tutor override %s=%r", key, value)
    return RuntimeConfig(**data)


async def get_runtime_config(use_cache: bool = True) -> RuntimeConfig:
    global _cache
    now = time.monotonic()
    if use_cache and _cache is not None and now - _cache[0] < _CACHE_TTL_SEC:
        return _cache[1]
    base = _from_settings()
    overrides: dict[str, Any] = {}
    try:
        raw = await redis.get(RUNTIME_CONFIG_KEY)
        if raw:
            overrides = json.loads(raw)
    except Exception as exc:  # Redis down: fall back to environment settings
        LOGGER.warning("AI tutor runtime overrides unavailable: %s", exc)
    cfg = apply_overrides(base, overrides)
    _cache = (now, cfg)
    return cfg


async def save_runtime_overrides(changes: dict[str, Any]) -> RuntimeConfig:
    global _cache
    current: dict[str, Any] = {}
    raw = await redis.get(RUNTIME_CONFIG_KEY)
    if raw:
        current = json.loads(raw)
    for key, value in changes.items():
        if key in EDITABLE_FIELDS:
            current[key] = value
    await redis.set(RUNTIME_CONFIG_KEY, json.dumps(current))
    _cache = None
    return await get_runtime_config(use_cache=False)


async def reset_runtime_overrides() -> RuntimeConfig:
    global _cache
    await redis.delete(RUNTIME_CONFIG_KEY)
    _cache = None
    return await get_runtime_config(use_cache=False)


def parse_json_setting(raw: str, default: Any) -> Any:
    try:
        value = json.loads(raw) if raw else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


# List prices (USD per 1M input/output tokens) for the default ZenMux models, used for cost
# estimates until AI_MODEL_PRICES overrides them. ZenMux discounts can make real cost lower.
DEFAULT_MODEL_PRICES: dict[str, tuple[float, float]] = {
    "deepseek/deepseek-v4.1-flash": (0.15, 0.60),
    "z-ai/glm-5.3-flash": (0.15, 0.50),
    "google/gemini-3.1-flash-lite": (0.25, 2.00),
}


def model_prices() -> dict[str, tuple[float, float]]:
    raw = parse_json_setting(get_settings().ai_model_prices, {})
    prices: dict[str, tuple[float, float]] = dict(DEFAULT_MODEL_PRICES)
    for model, pair in raw.items():
        try:
            prices[str(model)] = (float(pair[0]), float(pair[1]))
        except (TypeError, ValueError, IndexError):
            continue
    return prices


def validate_settings() -> list[str]:
    """Problems with the AI configuration. Empty list = OK (or tutor disabled)."""
    from classquiz.ai_tutor.providers.provider_registry import KNOWN_PROVIDERS, get_provider, normalize_provider_name

    s = get_settings()
    if not s.ai_tutor_enabled:
        return []
    problems: list[str] = []
    for label, name, model in (
        ("AI_DEFAULT_PROVIDER", s.ai_default_provider, s.ai_default_model),
        ("AI_SECONDARY_PROVIDER", s.ai_secondary_provider, s.ai_secondary_model),
        ("AI_MULTIMODAL_PROVIDER", s.ai_multimodal_provider, s.ai_multimodal_model),
    ):
        if not name:
            continue
        normalized = normalize_provider_name(name)
        if normalized not in KNOWN_PROVIDERS:
            problems.append(f"{label}={name!r} is not one of {', '.join(KNOWN_PROVIDERS)}")
            continue
        if not get_provider(normalized).is_configured():
            problems.append(f"{label}={normalized} has no API key/base URL configured")
        if not model:
            problems.append(f"{label} is set but its model is empty")
    if not 0 <= s.ai_temperature <= 2:
        problems.append("AI_TEMPERATURE must be between 0 and 2")
    if s.ai_max_output_tokens < 64:
        problems.append("AI_MAX_OUTPUT_TOKENS must be at least 64")
    if s.ai_max_tool_iterations < 0 or s.ai_max_tool_iterations > 10:
        problems.append("AI_MAX_TOOL_ITERATIONS must be between 0 and 10")
    try:
        if not isinstance(json.loads(s.ai_mcp_servers or "[]"), list):
            problems.append("AI_MCP_SERVERS must be a JSON list")
    except ValueError:
        problems.append("AI_MCP_SERVERS must be a JSON list")
    try:
        json.loads(s.ai_model_prices or "{}")
    except ValueError:
        problems.append("AI_MODEL_PRICES must be a JSON object")
    return problems
