# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""OpenRouter provider (OpenAI-compatible)."""

from __future__ import annotations

from classquiz.ai_tutor.providers.openai_compatible import OpenAICompatibleProvider

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"


class OpenRouterProvider(OpenAICompatibleProvider):
    subscription = False

    def __init__(self, api_key: str | None, base_url: str | None = None, site_url: str | None = None, **kwargs):
        headers = {"X-Title": "CMA Clash"}
        if site_url:
            headers["HTTP-Referer"] = site_url
        super().__init__("openrouter", base_url or DEFAULT_BASE_URL, api_key, extra_headers=headers, **kwargs)
