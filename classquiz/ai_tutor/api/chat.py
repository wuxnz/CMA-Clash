# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Chat messages over HTTP streaming (Server-Sent Events). Separate from Socket.IO game traffic."""

from __future__ import annotations

import json
import logging
import uuid
from typing import Any, AsyncIterator

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from classquiz.ai_tutor.api.deps import require_enabled
from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.schemas.conversation import MessageIn, RegenerateIn
from classquiz.ai_tutor.services.context_builder import build_context, context_request_from_storage
from classquiz.ai_tutor.services.conversation_manager import get_owned_conversation
from classquiz.ai_tutor.services.orchestrator import request_cancel, run_turn
from classquiz.ai_tutor.services.prompt_manager import ACTION_LABELS
from classquiz.ai_tutor.services.usage_tracker import (
    acquire_slot,
    check_limits,
    count_message,
    reject_duplicate,
    release_slot,
)
from classquiz.auth import get_current_user
from classquiz.db.models import User

LOGGER = logging.getLogger(__name__)
router = APIRouter()

SSE_HEADERS = {"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no", "Connection": "keep-alive"}


def sse(event: dict[str, Any]) -> str:
    return f"event: {event['type']}\ndata: {json.dumps(event, default=str)}\n\n"


async def _respond(events: AsyncIterator[dict], user_id: uuid.UUID, stream: bool):
    async def guarded() -> AsyncIterator[dict]:
        try:
            async for event in events:
                yield event
        except HTTPException as exc:
            detail = exc.detail if isinstance(exc.detail, dict) else {"message": str(exc.detail)}
            yield {"type": "error", "code": detail.get("code", "error"), "message": detail.get("message", "Error")}
        except Exception:
            LOGGER.exception("AI tutor turn failed")
            yield {"type": "error", "code": "internal_error", "message": "Something went wrong. Please try again."}
        finally:
            await release_slot(user_id)

    if stream:

        async def body():
            async for event in guarded():
                yield sse(event)

        return StreamingResponse(body(), media_type="text/event-stream", headers=SSE_HEADERS)

    collected: dict[str, Any] = {"events": []}
    async for event in guarded():
        if event["type"] in ("done", "error", "user_message"):
            collected[event["type"]] = event
        elif event["type"] == "status":
            collected["events"].append(event)
    if "done" in collected:
        return {
            "user_message": collected.get("user_message", {}).get("message"),
            "message": collected["done"]["message"],
        }
    err = collected.get("error") or {"code": "internal_error", "message": "No response"}
    status = 429 if "limit" in err["code"] else 503 if err["code"] == "provider_unavailable" else 400
    return JSONResponse(status_code=status, content={"detail": {"code": err["code"], "message": err["message"]}})


async def _context_for(conv, user, cfg):
    req = context_request_from_storage(conv.context_data, conv.context_type)
    return await build_context(req, user, live_hints_enabled=cfg.live_hints_enabled)


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: uuid.UUID,
    body: MessageIn,
    request: Request,
    user: User = Depends(get_current_user),
    cfg: RuntimeConfig = Depends(require_enabled),
):
    conv = await get_owned_conversation(conversation_id, user)
    content = body.content.strip()
    if not content and not body.action:
        raise HTTPException(status_code=422, detail="Message is empty.")
    display = content or ACTION_LABELS[body.action]
    if body.mode and body.mode != conv.tutoring_mode:
        await conv.update(tutoring_mode=body.mode)
    ctx = await _context_for(conv, user, cfg)
    await check_limits(user.id, cfg)
    if not body.voice:
        # Spoken turns can legitimately repeat ("say that again"); the generation slot below
        # already stops them from overlapping.
        await reject_duplicate(user.id, f"msg:{conv.id}", f"{body.action}:{content}")
    await acquire_slot(user.id, cfg)
    await count_message(user.id)
    events = run_turn(
        user=user,
        conversation=conv,
        ctx=ctx,
        cfg=cfg,
        user_text=display,
        display_text=display,
        action=body.action,
        mode=body.mode,
        voice=body.voice,
        is_disconnected=request.is_disconnected,
    )
    return await _respond(events, user.id, body.stream and cfg.streaming_enabled)


@router.post("/conversations/{conversation_id}/regenerate")
async def regenerate(
    conversation_id: uuid.UUID,
    body: RegenerateIn,
    request: Request,
    user: User = Depends(get_current_user),
    cfg: RuntimeConfig = Depends(require_enabled),
):
    conv = await get_owned_conversation(conversation_id, user)
    ctx = await _context_for(conv, user, cfg)
    # Regenerations count against the same daily limit (and never earn XP).
    await check_limits(user.id, cfg)
    await acquire_slot(user.id, cfg)
    await count_message(user.id)
    events = run_turn(
        user=user,
        conversation=conv,
        ctx=ctx,
        cfg=cfg,
        user_text="",
        display_text="",
        regenerate=True,
        voice=body.voice,
        is_disconnected=request.is_disconnected,
    )
    return await _respond(events, user.id, body.stream and cfg.streaming_enabled)


@router.post("/conversations/{conversation_id}/cancel")
async def cancel_generation(conversation_id: uuid.UUID, user: User = Depends(get_current_user)):
    conv = await get_owned_conversation(conversation_id, user)
    await request_cancel(conv.id)
    return {"cancelled": True}
