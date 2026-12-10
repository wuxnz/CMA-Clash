# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Conversation CRUD. Every query is scoped to the authenticated user."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query

from classquiz.ai_tutor.api.deps import require_enabled
from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.schemas.conversation import ConversationCreate, ConversationUpdate
from classquiz.ai_tutor.services.context_builder import build_context, context_request_from_storage
from classquiz.ai_tutor.services.conversation_manager import (
    conversation_messages,
    get_owned_conversation,
    message_citations,
    touch,
)
from classquiz.ai_tutor.services.orchestrator import message_out
from classquiz.auth import get_current_user
from classquiz.db.ai_models import AIConversation, AIStudentPreference
from classquiz.db.models import User

router = APIRouter()


def conversation_out(conv: AIConversation, context: dict | None = None) -> dict:
    return {
        "id": str(conv.id),
        "title": conv.title,
        "context_type": conv.context_type,
        "tutoring_mode": conv.tutoring_mode,
        "certification_id": str(conv.certification_id) if conv.certification_id else None,
        "topic_id": str(conv.topic_id) if conv.topic_id else None,
        "created_at": conv.created_at.isoformat() if conv.created_at else None,
        "updated_at": conv.updated_at.isoformat() if conv.updated_at else None,
        "context": context,
    }


@router.post("/conversations")
async def create_conversation(
    body: ConversationCreate,
    user: User = Depends(get_current_user),
    cfg: RuntimeConfig = Depends(require_enabled),
):
    ctx = await build_context(body.context, user, live_hints_enabled=cfg.live_hints_enabled)
    mode = body.tutoring_mode
    if body.tutoring_mode == "explain":
        pref = await AIStudentPreference.objects.get_or_none(user_id=user.id)
        if pref is not None:
            mode = pref.preferred_tutoring_mode
    title = body.title
    if not title:
        if ctx.question:
            title = f"Question: {ctx.question.get('text', '')[:50]}"
        elif ctx.topic:
            title = ctx.topic["name"]
        elif ctx.certification:
            title = ctx.certification["name"]
        else:
            title = "New conversation"
    conv = await AIConversation(
        user_id=user.id,
        title=title[:200],
        certification_id=ctx.certification_id,
        topic_id=ctx.topic_id,
        context_type=body.context.context_type,
        context_reference_id=str(body.context.quiz_id or body.context.game_pin or body.context.topic_slug or "")[:128]
        or None,
        context_data=body.context.model_dump(mode="json", exclude_none=True),
        tutoring_mode=mode,
    ).save()
    return conversation_out(conv, ctx.public_summary())


@router.get("/conversations")
async def list_conversations(
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
):
    rows = (
        await AIConversation.objects.filter(user_id=user.id)
        .order_by(AIConversation.updated_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [conversation_out(c) for c in rows]


@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: uuid.UUID, user: User = Depends(get_current_user)):
    conv = await get_owned_conversation(conversation_id, user)
    context = None
    try:
        ctx = await build_context(context_request_from_storage(conv.context_data, conv.context_type), user)
        context = ctx.public_summary()
    except HTTPException as exc:
        context = {"context_type": conv.context_type, "unavailable": True, "reason": exc.detail}
    messages = await conversation_messages(conv)
    citations = await message_citations([m.id for m in messages if m.role == "assistant"])
    return {
        **conversation_out(conv, context),
        "messages": [message_out(m, citations.get(m.id)) for m in messages if m.role in ("user", "assistant")],
    }


@router.patch("/conversations/{conversation_id}")
async def update_conversation(
    conversation_id: uuid.UUID, body: ConversationUpdate, user: User = Depends(get_current_user)
):
    conv = await get_owned_conversation(conversation_id, user)
    changes = body.model_dump(exclude_none=True)
    if changes:
        await touch(conv, **changes)
    return conversation_out(conv)


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: uuid.UUID, user: User = Depends(get_current_user)):
    conv = await get_owned_conversation(conversation_id, user)
    await conv.delete()
    return {"deleted": True}
