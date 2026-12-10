# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Execute model tool calls: allowlist, argument validation, timeouts, output limits, audit log."""

from __future__ import annotations

import asyncio
import json
import logging
import time

from pydantic import ValidationError

from classquiz.ai_tutor.providers.base import ToolCall
from classquiz.ai_tutor.tools.registry import ToolContext, ToolSpec

AUDIT = logging.getLogger("classquiz.ai_tutor.audit")
MAX_OUTPUT_CHARS = 6000
MAX_ARGUMENT_CHARS = 4000


async def execute_tool_call(call: ToolCall, tools: dict[str, ToolSpec], ctx: ToolContext) -> str:
    started = time.monotonic()
    spec = tools.get(call.name)
    outcome = "ok"
    try:
        if spec is None:
            outcome = "denied"
            return f"Error: tool '{call.name}' is not available."
        if len(call.arguments or "") > MAX_ARGUMENT_CHARS:
            outcome = "invalid"
            return "Error: arguments too large."
        try:
            raw_args = json.loads(call.arguments or "{}")
            if not isinstance(raw_args, dict):
                raise ValueError("arguments must be an object")
            args = spec.args_model.model_validate(raw_args)
        except (ValueError, ValidationError) as exc:
            outcome = "invalid"
            return f"Error: invalid arguments ({str(exc)[:300]})."
        try:
            output = await asyncio.wait_for(spec.handler(args, ctx), timeout=spec.timeout_sec)
        except asyncio.TimeoutError:
            outcome = "timeout"
            return "Error: the tool timed out."
        except Exception as exc:  # tools must never crash the chat
            outcome = "error"
            AUDIT.warning("tool %s failed: %s", call.name, exc)
            return "Error: the tool failed."
        text = output.text or ""
        if len(text) > MAX_OUTPUT_CHARS:
            text = text[:MAX_OUTPUT_CHARS] + "\n[truncated]"
        return text
    finally:
        entry = {
            "tool": call.name,
            "outcome": outcome,
            "ms": int((time.monotonic() - started) * 1000),
        }
        ctx.audit.append(entry)
        AUDIT.info(
            "ai_tool user=%s conversation=%s tool=%s outcome=%s ms=%s",
            ctx.user.id,
            ctx.conversation_id,
            call.name,
            outcome,
            entry["ms"],
        )
