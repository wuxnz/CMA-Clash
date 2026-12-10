# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""OpenCode Go subscription provider.

OpenCode Go is a flat monthly subscription with rolling (5 h), weekly and
monthly usage meters. Chat goes through its OpenAI-compatible endpoint
(``https://opencode.ai/inference/go/openai/v1``); text models with other native
APIs are translated by OpenCode. A stable ``x-opencode-session`` header per
conversation improves routing and prompt caching.
"""

from __future__ import annotations

from typing import Any

from classquiz.ai_tutor.providers.base import ChatRequest, ProviderError
from classquiz.ai_tutor.providers.openai_compatible import OpenAICompatibleProvider

DEFAULT_BASE_URL = "https://opencode.ai/inference/go/openai/v1"


class OpenCodeGoProvider(OpenAICompatibleProvider):
    # Subscription: no marginal per-token cost. Usage is bounded by the plan meters instead.
    subscription = True

    def __init__(self, api_key: str | None, base_url: str | None = None, **kwargs):
        super().__init__("opencode_go", base_url or DEFAULT_BASE_URL, api_key, **kwargs)

    def headers(self, request: ChatRequest | None = None) -> dict[str, str]:
        headers = super().headers(request)
        if request is not None and request.session_id:
            headers["x-opencode-session"] = request.session_id
        return headers

    def _root(self) -> str:
        """``https://opencode.ai/inference/go`` from the OpenAI-compatible base URL."""
        base = self.base_url
        for suffix in ("/openai/v1", "/v1"):
            if base.endswith(suffix):
                return base[: -len(suffix)]
        return base

    def models_url(self) -> str:
        return f"{self._root()}/v1/models"

    async def subscription_usage(self) -> dict[str, Any]:
        """Rolling / weekly / monthly meters: ``{status, percent, resetsAt}`` each."""
        if not self.is_configured():
            raise ProviderError("AI provider 'opencode_go' is not configured")
        async with self._client() as client:
            resp = await client.get(f"{self._root()}/v1/usage", headers=self.headers())
        if resp.status_code >= 400:
            self._raise_for_status(resp.status_code, resp.text)
        return resp.json()
