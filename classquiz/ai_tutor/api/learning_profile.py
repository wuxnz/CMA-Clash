# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Status, suggestions, learning profile, recommendations, preferences and personal usage."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends

from classquiz.ai_tutor.config import TTS_VOICES, get_runtime_config
from classquiz.ai_tutor.learning.recommendations import recommendations
from classquiz.ai_tutor.learning.weakness_detection import topic_mastery
from classquiz.ai_tutor.schemas.conversation import PreferencesIn
from classquiz.ai_tutor.services.model_router import candidate_routes
from classquiz.ai_tutor.services.prompt_manager import ACTION_LABELS, TUTORING_MODES
from classquiz.ai_tutor.services.usage_tracker import user_usage_summary
from classquiz.ai_tutor.services.voice import server_voice_available
from classquiz.auth import get_current_user, get_current_user_optional
from classquiz.db.ai_models import AIStudentPreference
from classquiz.db.cma_models import Certification, Topic
from classquiz.db.models import User

router = APIRouter()

MODE_LABELS = {
    "explain": "Explain",
    "socratic": "Guide me (Socratic)",
    "quiz_me": "Quiz me",
    "quick_review": "Quick review",
}


@router.get("/status")
async def tutor_status(user: User | None = Depends(get_current_user_optional)):
    cfg = await get_runtime_config()
    available = cfg.enabled and bool(candidate_routes(cfg))
    return {
        "enabled": cfg.enabled,
        "available": available,
        "signed_in": user is not None,
        "streaming": cfg.streaming_enabled,
        "modes": [{"id": m, "label": MODE_LABELS[m]} for m in TUTORING_MODES],
        "actions": [{"id": a, "label": label} for a, label in ACTION_LABELS.items() if a != "hint"],
        "practice_xp_enabled": cfg.practice_xp_enabled,
        "voice": {
            "enabled": cfg.voice_enabled,
            "server": server_voice_available(cfg),
            "voices": list(TTS_VOICES),
            "default_voice": cfg.tts_voice,
        },
        "disclaimer": (
            "The AI tutor is for exam study only. It can make mistakes and does not give medical advice. "
            "Check important facts against the cited sources."
        ),
    }


GENERAL_SUGGESTIONS = [
    "Explain a medical concept I'm stuck on",
    "Help me study for my CCMA exam",
    "Teach me EKG interpretation basics",
    "Explain the order of draw",
    "Quiz me on infection control",
    "Help me understand my mistakes",
]


@router.get("/suggestions")
async def suggestions(
    certification_slug: str | None = None,
    topic_slug: str | None = None,
    user: User | None = Depends(get_current_user_optional),
):
    items: list[str] = []
    if topic_slug:
        topic = await Topic.objects.get_or_none(slug=topic_slug)
        if topic is not None:
            items += [
                f"Give me a quick overview of {topic.name}",
                f"What are the most tested facts about {topic.name}?",
                f"Quiz me on {topic.name}",
                f"What mistakes do students make with {topic.name}?",
            ]
    elif certification_slug:
        cert = await Certification.objects.get_or_none(slug=certification_slug)
        if cert is not None:
            items += [
                f"Help me make a study plan for {cert.name}",
                f"What topics matter most on the {cert.name} exam?",
                f"Quiz me on {cert.name} fundamentals",
            ]
    if user is not None and len(items) < 6:
        try:
            for rec in (await recommendations(user.id))[:2]:
                items.append(rec["tutor_prompt"])
        except Exception:
            pass
    for s in GENERAL_SUGGESTIONS:
        if len(items) >= 6:
            break
        if s not in items:
            items.append(s)
    return {"suggestions": items[:6]}


@router.get("/learning-profile")
async def get_learning_profile(user: User = Depends(get_current_user)):
    mastery = await topic_mastery(user.id)
    return {
        "topics": mastery,
        "weak_topics": [m for m in mastery if m["status"] == "weak"],
        "summary": {
            status: sum(1 for m in mastery if m["status"] == status)
            for status in ("weak", "developing", "strong", "insufficient_data")
        },
    }


@router.get("/recommendations")
async def get_recommendations(user: User = Depends(get_current_user)):
    return {"recommendations": await recommendations(user.id)}


@router.get("/usage")
async def get_usage(user: User = Depends(get_current_user)):
    cfg = await get_runtime_config()
    return await user_usage_summary(user.id, cfg)


def _pref_out(pref: AIStudentPreference | None) -> dict:
    return {
        "preferred_tutoring_mode": pref.preferred_tutoring_mode if pref else "explain",
        "explanation_complexity": pref.explanation_complexity if pref else "standard",
        "personalization_enabled": pref.personalization_enabled if pref else True,
    }


@router.get("/preferences")
async def get_preferences(user: User = Depends(get_current_user)):
    return _pref_out(await AIStudentPreference.objects.get_or_none(user_id=user.id))


@router.put("/preferences")
async def put_preferences(body: PreferencesIn, user: User = Depends(get_current_user)):
    pref = await AIStudentPreference.objects.get_or_none(user_id=user.id)
    changes = body.model_dump(exclude_none=True)
    if pref is None:
        pref = await AIStudentPreference(user_id=user.id, **changes).save()
    elif changes:
        await pref.update(**changes, updated_at=datetime.now())
    return _pref_out(pref)
