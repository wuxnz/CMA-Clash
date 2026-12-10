# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException

from classquiz.ai_tutor.schemas.conversation import FeedbackIn
from classquiz.ai_tutor.services.conversation_manager import get_owned_conversation
from classquiz.auth import get_current_user
from classquiz.db.ai_models import AIDiscrepancyFlag, AIMessage, AIMessageFeedback
from classquiz.db.models import User

router = APIRouter()


@router.post("/conversations/{conversation_id}/feedback")
async def submit_feedback(conversation_id: uuid.UUID, body: FeedbackIn, user: User = Depends(get_current_user)):
    conv = await get_owned_conversation(conversation_id, user)
    message = await AIMessage.objects.get_or_none(id=body.message_id, conversation=conv.id, role="assistant")
    if message is None:
        raise HTTPException(status_code=404, detail="message not found")
    existing = await AIMessageFeedback.objects.get_or_none(user_id=user.id, message_id=message.id)
    if existing is not None:
        await existing.update(rating=body.rating, reason=body.reason, comment=body.comment, reviewed=False)
    else:
        await AIMessageFeedback(
            user_id=user.id,
            conversation_id=conv.id,
            message_id=message.id,
            rating=body.rating,
            reason=body.reason,
            comment=body.comment,
        ).save()
    if body.reason == "conflicts_with_answer_key" and conv.context_type in ("quiz_question", "game_question"):
        data = conv.context_data or {}
        await AIDiscrepancyFlag(
            quiz_id=data.get("quiz_id"),
            question_index=data.get("question_index"),
            reported_by=user.id,
            source="student",
            message_id=message.id,
            details=(body.comment or "Student reported a conflict between the tutor and the answer key.")[:1500],
        ).save()
    return {"ok": True}
