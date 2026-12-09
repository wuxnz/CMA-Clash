# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""ZenMux gateway provider (OpenAI-compatible, ``https://zenmux.ai/api/v1``).

Model ids use ZenMux slugs such as ``deepseek/<model>`` or ``z-ai/<model>``.
"""

from __future__ import annotations

from classquiz.ai_tutor.providers.openai_compatible import OpenAICompatibleProvider

DEFAULT_BASE_URL = "https://zenmux.ai/api/v1"


class ZenMuxProvider(OpenAICompatibleProvider):
    subscription = False

    def __init__(self, api_key: str | None, base_url: str | None = None, **kwargs):
        super().__init__("zenmux", base_url or DEFAULT_BASE_URL, api_key, **kwargs)
