# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

from __future__ import annotations

from fastapi import HTTPException

from classquiz.ai_tutor.config import RuntimeConfig, get_runtime_config


async def require_enabled() -> RuntimeConfig:
    cfg = await get_runtime_config()
    if not cfg.enabled:
        raise HTTPException(
            status_code=503, detail={"code": "ai_disabled", "message": "The AI tutor is turned off on this site."}
        )
    return cfg
