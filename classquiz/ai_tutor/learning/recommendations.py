# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Study recommendations that link straight to existing CMA Clash topics and quizzes."""

from __future__ import annotations

import uuid

from classquiz.ai_tutor.learning.weakness_detection import topic_mastery
from classquiz.db.models import Quiz

MAX_RECOMMENDATIONS = 5


async def _quiz_for_topic(topic_id: str) -> Quiz | None:
    return await Quiz.objects.filter(public=True, topic_id=uuid.UUID(topic_id)).order_by(Quiz.plays.desc()).first()


def _reason(row: dict) -> str:
    acc = row["accuracy_percent"]
    if row["status"] == "weak":
        base = f"{acc:.0f}% accuracy over {row['questions_answered']} questions" if acc is not None else "Low accuracy"
        if row.get("trend") == "declining":
            base += ", and recent answers are lower"
        return base
    if row["status"] == "developing":
        if row.get("trend") == "improving":
            return f"Improving ({row.get('recent_accuracy_percent')}% recently). Keep the momentum."
        return f"{acc:.0f}% accuracy. A focused review should push this into your strong topics."
    return "Not enough answers yet to judge. A short quiz will show where you stand."


async def recommendations(user_id: uuid.UUID) -> list[dict]:
    mastery = await topic_mastery(user_id)
    picks = [m for m in mastery if m["status"] in ("weak", "developing")][:MAX_RECOMMENDATIONS]
    out = []
    for row in picks:
        quiz = None
        try:
            quiz = await _quiz_for_topic(row["topic_id"])
        except Exception:
            quiz = None
        action = "Review" if row["status"] == "weak" else "Practice"
        out.append(
            {
                "topic_slug": row["topic_slug"],
                "topic_name": row["topic_name"],
                "certification_slug": row["certification_slug"],
                "status": row["status"],
                "title": f"{action} {row['topic_name']}",
                "reason": _reason(row),
                "study_path": f"/study/{row['topic_slug']}",
                "quiz_id": str(quiz.id) if quiz else None,
                "practice_path": f"/practice?quiz_id={quiz.id}" if quiz else None,
                "tutor_prompt": f"Help me review {row['topic_name']}. Start with what I'm most likely getting wrong.",
            }
        )
    return out
