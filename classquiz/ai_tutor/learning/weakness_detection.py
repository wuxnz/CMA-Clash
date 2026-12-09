# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Identify weak topics from existing CMA Clash statistics.

Sources (no duplicate tracking):
* ``UserTopicStat``: lifetime answered/correct per topic.
* ``XpEvent``: one event per answered question (``correct_answer`` = right,
  ``quiz_play`` with the per-answer amount = wrong), which gives recent accuracy.
* ``AIGeneratedPractice``: submitted private practice sessions.

A topic is only marked weak with enough evidence: a single wrong answer never
qualifies. The Wilson score interval keeps small samples from swinging the label.
"""

from __future__ import annotations

import math
import uuid
from datetime import datetime, timedelta

from classquiz.db.ai_models import AIGeneratedPractice
from classquiz.db.cma_models import Certification, Topic, UserTopicStat, XpEvent, XpSource

MIN_ANSWERS = 8
WEAK_UPPER_BOUND = 0.75  # even optimistically, accuracy is below 75%
STRONG_LOWER_BOUND = 0.75
RECENT_DAYS = 14
# Amounts used by gamification.service.record_answer_stats for a single answer.
_PER_ANSWER_CORRECT_XP = 15
_PER_ANSWER_WRONG_XP = 3


def wilson_interval(correct: int, total: int, z: float = 1.96) -> tuple[float, float]:
    if total <= 0:
        return 0.0, 1.0
    p = correct / total
    denom = 1 + z * z / total
    centre = p + z * z / (2 * total)
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return max(0.0, (centre - margin) / denom), min(1.0, (centre + margin) / denom)


def classify(correct: int, total: int) -> str:
    if total < MIN_ANSWERS:
        return "insufficient_data"
    low, high = wilson_interval(correct, total)
    if high < WEAK_UPPER_BOUND:
        return "weak"
    if low >= STRONG_LOWER_BOUND:
        return "strong"
    return "developing"


async def _recent_by_topic(user_id: uuid.UUID) -> dict[str, tuple[int, int]]:
    since = datetime.now() - timedelta(days=RECENT_DAYS)
    events = await XpEvent.objects.filter(
        user_id=user_id, created_at__gte=since, topic_id__isnull=False, note__isnull=True
    ).all()
    recent: dict[str, list[int]] = {}
    for ev in events:
        key = str(ev.topic_id)
        if ev.source == XpSource.CORRECT_ANSWER.value and ev.amount == _PER_ANSWER_CORRECT_XP:
            recent.setdefault(key, [0, 0])
            recent[key][0] += 1
            recent[key][1] += 1
        elif ev.source == XpSource.QUIZ_PLAY.value and ev.amount == _PER_ANSWER_WRONG_XP:
            recent.setdefault(key, [0, 0])
            recent[key][1] += 1
    return {k: (v[0], v[1]) for k, v in recent.items()}


async def _practice_by_topic(user_id: uuid.UUID) -> dict[str, tuple[int, int]]:
    sessions = await AIGeneratedPractice.objects.filter(user_id=user_id, submitted_at__isnull=False).all()
    out: dict[str, list[int]] = {}
    for s in sessions:
        if not s.topic_id or not s.score_total:
            continue
        slot = out.setdefault(str(s.topic_id), [0, 0])
        slot[0] += s.score_correct or 0
        slot[1] += s.score_total or 0
    return {k: (v[0], v[1]) for k, v in out.items()}


async def topic_mastery(user_id: uuid.UUID) -> list[dict]:
    stats = await UserTopicStat.objects.filter(user_id=user_id).all()
    topics = {str(t.id): t for t in await Topic.objects.all()}
    certs = {str(c.id): c for c in await Certification.objects.all()}
    recent = await _recent_by_topic(user_id)
    practice = await _practice_by_topic(user_id)
    rows = []
    seen = set()
    for stat in stats:
        key = str(stat.topic_id)
        seen.add(key)
        rows.append((key, stat.questions_correct, stat.questions_answered))
    for key in practice:
        if key not in seen:
            rows.append((key, 0, 0))
    out = []
    for key, correct, answered in rows:
        topic = topics.get(key)
        if topic is None:
            continue
        cert_obj = getattr(topic, "certification", None)
        cert_id = str(cert_obj.id if hasattr(cert_obj, "id") else cert_obj) if cert_obj else None
        cert = certs.get(cert_id) if cert_id else None
        p_correct, p_total = practice.get(key, (0, 0))
        combined_correct = correct + p_correct
        combined_total = answered + p_total
        r_correct, r_total = recent.get(key, (0, 0))
        out.append(
            {
                "topic_id": key,
                "topic_slug": topic.slug,
                "topic_name": topic.name,
                "certification_slug": cert.slug if cert else None,
                "certification_name": cert.name if cert else None,
                "questions_answered": answered,
                "questions_correct": correct,
                "accuracy_percent": round(100 * correct / answered, 1) if answered else None,
                "recent_answered": r_total,
                "recent_accuracy_percent": round(100 * r_correct / r_total, 1) if r_total else None,
                "practice_answered": p_total,
                "practice_accuracy_percent": round(100 * p_correct / p_total, 1) if p_total else None,
                "status": classify(combined_correct, combined_total),
                "trend": _trend(correct, answered, r_correct, r_total),
            }
        )
    order = {"weak": 0, "developing": 1, "insufficient_data": 2, "strong": 3}
    out.sort(key=lambda r: (order[r["status"]], r["accuracy_percent"] if r["accuracy_percent"] is not None else 101))
    return out


def _trend(correct: int, answered: int, r_correct: int, r_total: int) -> str | None:
    if r_total < 5 or answered < MIN_ANSWERS or answered == r_total:
        return None
    older_total = answered - r_total
    older_correct = correct - r_correct
    if older_total <= 0:
        return None
    delta = r_correct / r_total - older_correct / older_total
    if delta >= 0.1:
        return "improving"
    if delta <= -0.1:
        return "declining"
    return "steady"


async def learning_profile(user_id: uuid.UUID) -> dict:
    mastery = await topic_mastery(user_id)
    return {
        "weak_topics": [m for m in mastery if m["status"] == "weak"][:5],
        "developing_topics": [m for m in mastery if m["status"] == "developing"][:5],
        "strong_topics": [m["topic_name"] for m in mastery if m["status"] == "strong"][:10],
        "topics_tracked": len(mastery),
    }


def personalization_summary(profile: dict) -> dict:
    """Compact profile for the system context (names and rounded numbers only)."""
    return {
        "weak_topics": [
            {"topic": t["topic_name"], "accuracy_percent": t["accuracy_percent"]} for t in profile["weak_topics"][:3]
        ],
        "developing_topics": [t["topic_name"] for t in profile["developing_topics"][:3]],
        "strong_topics": profile["strong_topics"][:5],
    }
