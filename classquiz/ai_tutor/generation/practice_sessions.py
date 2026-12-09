# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Serve, grade and (optionally) reward private AI practice sessions."""

from __future__ import annotations

import logging
from datetime import date, datetime, time as dtime

from fastapi import HTTPException

from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.generation.question_validator import normalize
from classquiz.db.ai_models import AIGeneratedPractice
from classquiz.db.cma_models import XpEvent
from classquiz.db.models import User

LOGGER = logging.getLogger(__name__)

AI_PRACTICE_XP_SOURCE = "ai_practice"
MIN_QUESTIONS_FOR_XP = 5
MIN_SCORE_FOR_XP = 0.6


def practice_out(p: AIGeneratedPractice, *, reveal: bool | None = None) -> dict:
    """Answers and explanations stay hidden until the session is submitted."""
    reveal = p.submitted_at is not None if reveal is None else reveal
    questions = []
    for i, q in enumerate(p.question_data or []):
        item = {
            "index": i,
            "question": q.get("question"),
            "choices": q.get("choices") or [],
            "format": q.get("format"),
            "difficulty": q.get("difficulty"),
        }
        if reveal:
            item.update(
                {
                    "correct_answer": q.get("correct_answer"),
                    "explanation": q.get("explanation"),
                    "incorrect_explanations": q.get("incorrect_explanations") or {},
                    "references": q.get("references") or [],
                    "your_answer": (
                        p.submitted_answers[i] if p.submitted_answers and i < len(p.submitted_answers) else None
                    ),
                    "correct": (p.validation_report or {}).get("grading", {}).get(str(i)),
                }
            )
        questions.append(item)
    return {
        "id": str(p.id),
        "certification_id": str(p.certification_id) if p.certification_id else None,
        "topic_id": str(p.topic_id) if p.topic_id else None,
        "difficulty": p.difficulty,
        "question_format": p.question_format,
        "validation_status": p.validation_status,
        "question_count": len(p.question_data or []),
        "questions": questions,
        "submitted": p.submitted_at is not None,
        "score_correct": p.score_correct,
        "score_total": p.score_total,
        "xp_awarded": p.xp_awarded,
        "created_at": p.created_at.isoformat() if p.created_at else None,
        "notice": "AI-generated practice. Private to you and not an official CMA Clash question bank item.",
    }


def grade_answer(question: dict, answer: str | None) -> bool:
    if answer is None:
        return False
    key = normalize(question.get("correct_answer") or "")
    given = normalize(answer)
    if not key or not given:
        return False
    if question.get("format") != "short_answer":
        return given == key
    if given == key:
        return True
    key_terms = set(key.split())
    return bool(key_terms) and key_terms.issubset(set(given.split()))


async def _xp_sessions_today(user_id) -> int:
    start = datetime.combine(date.today(), dtime.min)
    return await XpEvent.objects.filter(user_id=user_id, source=AI_PRACTICE_XP_SOURCE, created_at__gte=start).count()


async def submit_practice(user: User, practice: AIGeneratedPractice, answers: list[str | None], cfg: RuntimeConfig):
    if practice.submitted_at is not None:
        raise HTTPException(status_code=409, detail="This practice session was already submitted.")
    questions = practice.question_data or []
    if not questions:
        raise HTTPException(status_code=409, detail="This practice session has no questions.")
    padded = (list(answers) + [None] * len(questions))[: len(questions)]
    grading = {str(i): grade_answer(q, padded[i]) for i, q in enumerate(questions)}
    correct = sum(1 for ok in grading.values() if ok)
    report = dict(practice.validation_report or {})
    report["grading"] = grading
    xp = 0
    if (
        cfg.practice_xp_enabled
        and len(questions) >= MIN_QUESTIONS_FOR_XP
        and correct / len(questions) >= MIN_SCORE_FOR_XP
        and await _xp_sessions_today(user.id) < cfg.practice_xp_daily_sessions
    ):
        from classquiz.gamification.service import award_xp

        xp = max(1, round(cfg.practice_xp_per_session * correct / len(questions)))
        await award_xp(
            user.id,
            xp,
            AI_PRACTICE_XP_SOURCE,
            certification_id=practice.certification_id,
            topic_id=practice.topic_id,
            note=f"ai_practice:{practice.id}",
        )
    await practice.update(
        submitted_answers=padded,
        score_correct=correct,
        score_total=len(questions),
        submitted_at=datetime.now(),
        validation_report=report,
        xp_awarded=xp,
    )
    return practice
