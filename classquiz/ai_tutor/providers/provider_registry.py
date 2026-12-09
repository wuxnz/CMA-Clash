# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Builds chat providers from server-side settings. Credentials never leave the backend."""

from __future__ import annotations

from functools import lru_cache

from classquiz.ai_tutor.providers.base import ChatProvider, ProviderNotConfigured
from classquiz.ai_tutor.providers.opencode_go import OpenCodeGoProvider
from classquiz.ai_tutor.providers.openai_compatible import OpenAICompatibleProvider
from classquiz.ai_tutor.providers.openrouter import OpenRouterProvider
from classquiz.ai_tutor.providers.zenmux import ZenMuxProvider
from classquiz.config import settings as get_settings

KNOWN_PROVIDERS = ("opencode_go", "zenmux", "openrouter", "custom")

# Aliases accepted in configuration (e.g. "opencode-go").
_ALIASES = {
    "opencode-go": "opencode_go",
    "opencodego": "opencode_go",
    "opencode": "opencode_go",
    "zen-mux": "zenmux",
    "openai_compatible": "custom",
    "openai-compatible": "custom",
}


def normalize_provider_name(name: str | None) -> str | None:
    if not name:
        return None
    key = name.strip().lower()
    return _ALIASES.get(key, key)


def _build(name: str) -> ChatProvider:
    s = get_settings()
    common = {"timeout_sec": s.ai_request_timeout_sec, "max_retries": s.ai_max_retries}
    if name == "opencode_go":
        return OpenCodeGoProvider(s.opencode_go_api_key, s.opencode_go_base_url, **common)
    if name == "zenmux":
        return ZenMuxProvider(s.zenmux_api_key, s.zenmux_base_url, **common)
    if name == "openrouter":
        return OpenRouterProvider(s.openrouter_api_key, s.openrouter_base_url, site_url=s.root_address, **common)
    if name == "custom":
        return OpenAICompatibleProvider("custom", s.ai_base_url, s.ai_api_key, **common)
    raise ProviderNotConfigured(name)


@lru_cache(maxsize=None)
def get_provider(name: str) -> ChatProvider:
    normalized = normalize_provider_name(name)
    if normalized not in KNOWN_PROVIDERS:
        raise ProviderNotConfigured(name)
    return _build(normalized)


def provider_status() -> list[dict]:
    """Which providers have credentials. Safe to show admins: no keys, no URLs with secrets."""
    out = []
    for name in KNOWN_PROVIDERS:
        provider = get_provider(name)
        out.append(
            {
                "name": name,
                "configured": provider.is_configured(),
                "subscription": bool(getattr(provider, "subscription", False)),
            }
        )
    return out


def reset_provider_cache() -> None:
    get_provider.cache_clear()
