# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Conversation ownership, history windowing and summarization."""

from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime

from fastapi import HTTPException

from classquiz.ai_tutor.providers.base import ChatMessage, ChatRequest
from classquiz.db.ai_models import AIConversation, AIMessage, AIMessageCitation
from classquiz.db.models import User

LOGGER = logging.getLogger(__name__)

HISTORY_CHAR_BUDGET = 12_000
KEEP_RECENT_MESSAGES = 8
SUMMARY_TRIGGER = 16


async def get_owned_conversation(conversation_id: uuid.UUID, user: User) -> AIConversation:
    conv = await AIConversation.objects.get_or_none(id=conversation_id, user_id=user.id)
    if conv is None:
        raise HTTPException(status_code=404, detail="conversation not found")
    return conv


async def conversation_messages(conv: AIConversation) -> list[AIMessage]:
    return (
        await AIMessage.objects.filter(conversation=conv.id)
        .order_by([AIMessage.created_at.asc(), AIMessage.id.asc()])
        .all()
    )


async def message_citations(message_ids: list[uuid.UUID]) -> dict[uuid.UUID, list[AIMessageCitation]]:
    if not message_ids:
        return {}
    rows = await AIMessageCitation.objects.filter(message__id__in=message_ids).all()
    out: dict[uuid.UUID, list[AIMessageCitation]] = {}
    for row in rows:
        mid = row.message.id if row.message else None
        if mid is not None:
            out.setdefault(mid, []).append(row)
    for items in out.values():
        items.sort(key=lambda c: int(c.marker[1:]) if c.marker[1:].isdigit() else 0)
    return out


def history_for_prompt(conv: AIConversation, messages: list[AIMessage]) -> list[ChatMessage]:
    """Recent turns within a character budget; older turns are represented by the stored summary."""
    usable = [m for m in messages if m.role in ("user", "assistant") and m.status in ("complete", "cancelled")]
    usable = usable[conv.summarized_message_count :] if conv.summary else usable
    picked: list[ChatMessage] = []
    used = 0
    for msg in reversed(usable):
        content = msg.content or ""
        if used + len(content) > HISTORY_CHAR_BUDGET and picked:
            break
        if len(content) > HISTORY_CHAR_BUDGET:
            content = content[-HISTORY_CHAR_BUDGET:]
        picked.append(ChatMessage(role=msg.role, content=content))
        used += len(content)
    picked.reverse()
    # A history must not start with an assistant turn for some providers.
    while picked and picked[0].role == "assistant":
        picked.pop(0)
    return picked


def title_from_text(text: str) -> str:
    text = " ".join(text.split())
    return (text[:57] + "…") if len(text) > 60 else (text or "New conversation")


async def touch(conv: AIConversation, **fields) -> None:
    fields["updated_at"] = datetime.now()
    await conv.update(**fields)


async def maybe_summarize(conv: AIConversation, user_id: uuid.UUID) -> None:
    """Summarize older turns once a conversation gets long (keeps prompts small and cheap)."""
    from classquiz.ai_tutor.config import get_runtime_config
    from classquiz.ai_tutor.services import prompt_manager
    from classquiz.ai_tutor.services.model_router import candidate_routes, chat_with_failover
    from classquiz.ai_tutor.services.usage_tracker import record_usage

    messages = [
        m
        for m in await conversation_messages(conv)
        if m.role in ("user", "assistant") and m.status in ("complete", "cancelled")
    ]
    if len(messages) - conv.summarized_message_count < SUMMARY_TRIGGER:
        return
    cutoff = len(messages) - KEEP_RECENT_MESSAGES
    older = messages[:cutoff]
    transcript = "\n".join(f"{m.role.upper()}: {(m.content or '')[:1500]}" for m in older)
    if conv.summary:
        transcript = f"Earlier summary: {conv.summary}\n\n{transcript}"
    cfg = await get_runtime_config()
    routes = candidate_routes(cfg)
    started = time.monotonic()
    try:
        result, route = await chat_with_failover(
            routes,
            ChatRequest(
                messages=[
                    ChatMessage(role="system", content=prompt_manager.load("summarize")),
                    ChatMessage(role="user", content=transcript[-20_000:]),
                ],
                model=cfg.default_model,
                temperature=0.2,
                max_output_tokens=300,
                session_id=f"summary-{conv.id}",
            ),
        )
    except Exception as exc:
        LOGGER.info("Conversation summary skipped: %s", exc)
        return
    await record_usage(
        user_id=user_id,
        provider=route.provider,
        model=route.model,
        usage=result.usage,
        purpose="summary",
        latency_ms=int((time.monotonic() - started) * 1000),
        conversation_id=conv.id,
    )
    if result.content.strip():
        await conv.update(summary=result.content.strip()[:2000], summarized_message_count=cutoff)
