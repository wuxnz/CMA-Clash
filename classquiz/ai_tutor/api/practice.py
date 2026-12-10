# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Private AI practice sessions. Generated questions never enter shared quizzes or live games."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query

from classquiz.ai_tutor.api.deps import require_enabled
from classquiz.ai_tutor.config import RuntimeConfig, get_runtime_config
from classquiz.ai_tutor.generation.practice_sessions import practice_out, submit_practice
from classquiz.ai_tutor.generation.question_generator import generate_practice
from classquiz.ai_tutor.schemas.practice import PracticeGenerateIn, PracticeSubmitIn
from classquiz.ai_tutor.services.usage_tracker import check_limits, count_message, generation_slot
from classquiz.auth import get_current_user
from classquiz.db.ai_models import AIGeneratedPractice
from classquiz.db.models import User

router = APIRouter()


async def _owned(practice_id: uuid.UUID, user: User) -> AIGeneratedPractice:
    practice = await AIGeneratedPractice.objects.get_or_none(id=practice_id, user_id=user.id)
    if practice is None:
        raise HTTPException(status_code=404, detail="practice session not found")
    return practice


@router.post("/practice/generate")
async def generate(
    body: PracticeGenerateIn, user: User = Depends(get_current_user), cfg: RuntimeConfig = Depends(require_enabled)
):
    await check_limits(user.id, cfg)
    async with generation_slot(user.id, cfg):
        await count_message(user.id)
        practice = await generate_practice(user, body, cfg)
    if not practice.question_data:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "no_valid_questions",
                "message": "None of the generated questions passed validation. Try again or pick another topic.",
                "practice_id": str(practice.id),
            },
        )
    return practice_out(practice)


@router.get("/practice")
async def list_practice(
    limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), user: User = Depends(get_current_user)
):
    rows = (
        await AIGeneratedPractice.objects.filter(user_id=user.id)
        .exclude(validation_status="rejected")
        .order_by(AIGeneratedPractice.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    out = []
    for p in rows:
        item = practice_out(p)
        item.pop("questions")
        out.append(item)
    return out


@router.get("/practice/{practice_id}")
async def get_practice(practice_id: uuid.UUID, user: User = Depends(get_current_user)):
    return practice_out(await _owned(practice_id, user))


@router.post("/practice/{practice_id}/submit")
async def submit(practice_id: uuid.UUID, body: PracticeSubmitIn, user: User = Depends(get_current_user)):
    practice = await _owned(practice_id, user)
    cfg = await get_runtime_config()
    practice = await submit_practice(user, practice, body.answers, cfg)
    return practice_out(practice)
