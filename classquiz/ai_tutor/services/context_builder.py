# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Build tutor context from CMA Clash entities, server-side.

The client only sends references (quiz id + question index, game pin, topic
slug). Content, answer keys and explanations are loaded and authorized here.
While a live game or battle question is still open, the answer key,
explanation and references are withheld so they can never reach the model or
the browser through the tutor.
"""

from __future__ import annotations

import json
import logging
import uuid
from dataclasses import dataclass, field
from typing import Any

from fastapi import HTTPException

from classquiz.ai_tutor.retrieval.sources import Source
from classquiz.ai_tutor.schemas.context import ContextRequest
from classquiz.config import redis
from classquiz.db.ai_models import AIGeneratedPractice
from classquiz.db.cma_models import Certification, Topic
from classquiz.db.models import PlayGame, Quiz, QuizQuestion, QuizQuestionType, User

LOGGER = logging.getLogger(__name__)

LETTERS = "ABCDEFGH"


@dataclass
class TutorContext:
    context_type: str = "general"
    certification: dict | None = None
    topic: dict | None = None
    quiz: dict | None = None
    question: dict | None = None
    # True while a live/battle question is open: no answer key, explanation or references.
    protected: bool = False
    assessment_status: str | None = None  # open | closed | upcoming
    sources: list[Source] = field(default_factory=list)
    quiz_id: uuid.UUID | None = None
    question_index: int | None = None
    game_pin: str | None = None
    exclude_quiz_ids: list[str] = field(default_factory=list)
    # Server-only: answers withheld from the model, used to check responses for leaks.
    withheld_answers: list[str] = field(default_factory=list, repr=False)

    @property
    def certification_id(self) -> uuid.UUID | None:
        return uuid.UUID(self.certification["id"]) if self.certification else None

    @property
    def topic_id(self) -> uuid.UUID | None:
        return uuid.UUID(self.topic["id"]) if self.topic else None

    def search_hint(self) -> str:
        parts = []
        if self.question:
            parts.append(self.question.get("text", ""))
        if self.topic:
            parts.append(self.topic["name"])
        return " ".join(p for p in parts if p)[:500]

    def to_prompt_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"context_type": self.context_type}
        if self.certification:
            data["certification"] = self.certification["name"]
        if self.topic:
            data["topic"] = self.topic["name"]
            if self.topic.get("description"):
                data["topic_description"] = self.topic["description"]
        if self.quiz:
            data["quiz"] = {k: v for k, v in self.quiz.items() if k in ("title", "difficulty")}
            if self.quiz.get("difficulty"):
                data["difficulty"] = self.quiz["difficulty"]
        if self.question:
            data["question"] = self.question
        if self.protected:
            data["assessment_status"] = self.assessment_status or "open"
            data["answer_policy"] = (
                "This question is part of an active game or battle. The answer key is withheld. "
                "Give at most a brief conceptual hint. Do not state, imply, or eliminate answer choices."
            )
        return data

    def public_summary(self) -> dict[str, Any]:
        """Safe to return to the browser."""
        out: dict[str, Any] = {"context_type": self.context_type, "protected": self.protected}
        if self.certification:
            out["certification"] = {"slug": self.certification["slug"], "name": self.certification["name"]}
        if self.topic:
            out["topic"] = {"slug": self.topic["slug"], "name": self.topic["name"]}
        if self.quiz:
            out["quiz"] = {"id": self.quiz["id"], "title": self.quiz["title"]}
        if self.question:
            out["question"] = {
                "text": self.question.get("text"),
                "index": self.question_index,
                "has_student_answer": bool(self.question.get("student_answer")),
            }
        return out


# -- helpers --------------------------------------------------------------------------


def _as_question(raw: Any) -> QuizQuestion:
    if isinstance(raw, QuizQuestion):
        return raw
    if isinstance(raw, str):
        raw = json.loads(raw)
    return QuizQuestion.model_validate(raw)


def _choice_text(answer: Any) -> str:
    if isinstance(answer, dict):
        return str(answer.get("answer", ""))
    return str(getattr(answer, "answer", ""))


def _choice_right(answer: Any) -> bool:
    if isinstance(answer, dict):
        return bool(answer.get("right"))
    return bool(getattr(answer, "right", False))


def question_choices(question: QuizQuestion) -> list[str]:
    if isinstance(question.answers, list):
        return [_choice_text(a) for a in question.answers]
    return []


def correct_answers(question: QuizQuestion) -> list[str]:
    q_type = question.type or QuizQuestionType.ABCD
    if q_type in (QuizQuestionType.ABCD, QuizQuestionType.CHECK) and isinstance(question.answers, list):
        return [_choice_text(a) for a in question.answers if _choice_right(a)]
    if q_type == QuizQuestionType.TEXT and isinstance(question.answers, list):
        return [_choice_text(a) for a in question.answers]
    if q_type == QuizQuestionType.ORDER and isinstance(question.answers, list):
        return [" → ".join(_choice_text(a) for a in question.answers)]
    if q_type == QuizQuestionType.RANGE and hasattr(question.answers, "min_correct"):
        return [f"{question.answers.min_correct} to {question.answers.max_correct}"]
    return []


def resolve_student_answer(student_answer: int | str | None, choices: list[str]) -> str | None:
    """Map the student's claimed answer onto a real choice. Unknown values are dropped."""
    if student_answer is None:
        return None
    if isinstance(student_answer, int):
        return choices[student_answer] if 0 <= student_answer < len(choices) else None
    text = str(student_answer).strip()
    if not choices:
        return text[:300] or None
    for choice in choices:
        if choice.strip().lower() == text.lower():
            return choice
    if len(text) == 1 and text.upper() in LETTERS[: len(choices)]:
        return choices[LETTERS.index(text.upper())]
    return None


def _question_payload(question: QuizQuestion, *, include_key: bool, student_answer: int | str | None) -> dict[str, Any]:
    choices = question_choices(question)
    payload: dict[str, Any] = {
        "text": question.question,
        "type": (question.type or QuizQuestionType.ABCD).value,
    }
    if choices:
        payload["choices"] = [f"{LETTERS[i]}. {c}" if i < len(LETTERS) else c for i, c in enumerate(choices)]
    if include_key:
        payload["correct_answer"] = "; ".join(correct_answers(question)) or None
        payload["explanation"] = question.explanation
        payload["references"] = question.references or []
        resolved = resolve_student_answer(student_answer, choices)
        if resolved is not None:
            payload["student_answer"] = resolved
            correct = correct_answers(question)
            payload["student_was_correct"] = resolved in correct if correct else None
    return payload


def question_sources(question: QuizQuestion, source_id: str, title: str) -> list[Source]:
    sources: list[Source] = []
    if question.explanation:
        sources.append(
            Source(
                source_type="question_explanation",
                source_id=source_id,
                title=f"CMA Clash explanation: {title}",
                snippet=question.explanation,
                publisher="CMA Clash",
                score=10.0,
            )
        )
    for i, ref in enumerate(question.references or []):
        ref = str(ref).strip()
        if not ref:
            continue
        is_url = ref.startswith("http://") or ref.startswith("https://")
        sources.append(
            Source(
                source_type="question_reference",
                source_id=f"{source_id}:ref{i}",
                title=ref if not is_url else f"Reference for {title}",
                snippet="Reference attached to this CMA Clash question.",
                url=ref if is_url else None,
                score=9.0,
            )
        )
    return sources


def topic_sources(topic: Topic) -> list[Source]:
    sources = []
    for i, block in enumerate(topic.study_content or []):
        if not isinstance(block, dict):
            continue
        bullets = block.get("bullets") or []
        snippet = block.get("summary", "")
        if bullets:
            snippet = snippet + "\n- " + "\n- ".join(str(b) for b in bullets)
        sources.append(
            Source(
                source_type="study_guide",
                source_id=f"topic:{topic.slug}:{i}",
                title=str(block.get("title") or topic.name),
                snippet=snippet,
                url=block.get("url"),
                publisher=block.get("source"),
                section=topic.name,
                score=5.0,
            )
        )
    return sources


async def _cert_dict(cert_id: Any) -> dict | None:
    if not cert_id:
        return None
    cert = await Certification.objects.get_or_none(id=cert_id)
    if cert is None:
        return None
    return {"id": str(cert.id), "slug": cert.slug, "name": cert.name}


def _topic_cert_id(topic: Topic) -> Any:
    cert = getattr(topic, "certification", None)
    if cert is None:
        return None
    return cert if isinstance(cert, uuid.UUID) else getattr(cert, "id", None)


async def _topic_dict(topic_id: Any) -> tuple[dict | None, Topic | None]:
    if not topic_id:
        return None, None
    topic = await Topic.objects.get_or_none(id=topic_id)
    if topic is None:
        return None, None
    return {"id": str(topic.id), "slug": topic.slug, "name": topic.name, "description": topic.description}, topic


def _quiz_dict(quiz: Quiz) -> dict:
    return {"id": str(quiz.id), "title": quiz.title, "difficulty": quiz.difficulty}


async def load_authorized_quiz(quiz_id: uuid.UUID, user: User) -> Quiz:
    quiz = await Quiz.objects.get_or_none(id=quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail="quiz not found")
    owner = quiz.user_id.id if hasattr(quiz.user_id, "id") else quiz.user_id
    if not quiz.public and owner != user.id:
        raise HTTPException(status_code=404, detail="quiz not found")
    return quiz


async def _apply_quiz_taxonomy(ctx: TutorContext, quiz: Quiz) -> None:
    ctx.quiz = _quiz_dict(quiz)
    ctx.certification = await _cert_dict(quiz.certification_id)
    ctx.topic, topic = await _topic_dict(quiz.topic_id)
    if topic is not None:
        ctx.sources.extend(topic_sources(topic))


# -- live game state ---------------------------------------------------------------------


def game_question_status(game: PlayGame, index: int) -> str:
    """open = answering in progress, upcoming = not reached yet, closed = revealed."""
    if index > game.current_question:
        return "upcoming"
    if index == game.current_question and (game.question_show or not game.started):
        return "open"
    return "closed"


async def load_game(game_pin: str) -> PlayGame | None:
    raw = await redis.get(f"game:{game_pin}")
    if not raw:
        return None
    try:
        return PlayGame.model_validate_json(raw)
    except Exception:
        LOGGER.warning("Unreadable game state for pin %s", game_pin)
        return None


# -- main entry point -------------------------------------------------------------------


async def build_context(req: ContextRequest, user: User, *, live_hints_enabled: bool = True) -> TutorContext:
    ctx = TutorContext(context_type=req.context_type)

    if req.context_type == "certification" and req.certification_slug:
        cert = await Certification.objects.get_or_none(slug=req.certification_slug)
        if cert is None:
            raise HTTPException(status_code=404, detail="certification not found")
        ctx.certification = {"id": str(cert.id), "slug": cert.slug, "name": cert.name}

    elif req.context_type == "topic" and req.topic_slug:
        topic = await Topic.objects.get_or_none(slug=req.topic_slug)
        if topic is None:
            raise HTTPException(status_code=404, detail="topic not found")
        ctx.topic = {"id": str(topic.id), "slug": topic.slug, "name": topic.name, "description": topic.description}
        ctx.certification = await _cert_dict(_topic_cert_id(topic))
        ctx.sources.extend(topic_sources(topic))

    elif req.context_type == "quiz" and req.quiz_id:
        quiz = await load_authorized_quiz(req.quiz_id, user)
        ctx.quiz_id = quiz.id
        await _apply_quiz_taxonomy(ctx, quiz)

    elif req.context_type == "quiz_question":
        if req.quiz_id is None or req.question_index is None:
            raise HTTPException(status_code=422, detail="quiz_id and question_index are required")
        quiz = await load_authorized_quiz(req.quiz_id, user)
        questions = quiz.questions or []
        if req.question_index >= len(questions):
            raise HTTPException(status_code=404, detail="question not found")
        question = _as_question(questions[req.question_index])
        ctx.quiz_id = quiz.id
        ctx.question_index = req.question_index
        await _apply_quiz_taxonomy(ctx, quiz)
        ctx.question = _question_payload(question, include_key=True, student_answer=req.student_answer)
        ctx.sources[:0] = question_sources(
            question, f"quiz:{quiz.id}:q{req.question_index}", f"{quiz.title}, question {req.question_index + 1}"
        )

    elif req.context_type == "game_question":
        if not req.game_pin or req.question_index is None:
            raise HTTPException(status_code=422, detail="game_pin and question_index are required")
        game = await load_game(req.game_pin)
        if game is None:
            raise HTTPException(status_code=404, detail="game not found")
        if req.question_index >= len(game.questions):
            raise HTTPException(status_code=404, detail="question not found")
        question = _as_question(game.questions[req.question_index])
        status = game_question_status(game, req.question_index)
        ctx.game_pin = req.game_pin
        ctx.question_index = req.question_index
        ctx.assessment_status = status
        try:
            quiz_uuid = uuid.UUID(str(game.quiz_id))
            quiz = await Quiz.objects.get_or_none(id=quiz_uuid)
        except ValueError:
            quiz = None
        if quiz is not None:
            ctx.quiz_id = quiz.id
            ctx.exclude_quiz_ids.append(str(quiz.id))
            await _apply_quiz_taxonomy(ctx, quiz)
        if status == "closed":
            ctx.question = _question_payload(question, include_key=True, student_answer=req.student_answer)
            ctx.sources[:0] = question_sources(
                question,
                f"game:{game.game_id}:q{req.question_index}",
                f"{game.title}, question {req.question_index + 1}",
            )
            ctx.exclude_quiz_ids.clear()
        else:
            if status == "upcoming" or not live_hints_enabled:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "code": "assessment_active",
                        "message": "The tutor is available after this question closes.",
                    },
                )
            ctx.protected = True
            ctx.withheld_answers = correct_answers(question)
            # Study-guide sources are fine for a hint; question-bank sources from this quiz are not.
            ctx.question = _question_payload(question, include_key=False, student_answer=None)

    elif req.context_type == "practice" and req.practice_id:
        practice = await AIGeneratedPractice.objects.get_or_none(id=req.practice_id, user_id=user.id)
        if practice is None:
            raise HTTPException(status_code=404, detail="practice session not found")
        ctx.certification = await _cert_dict(practice.certification_id)
        ctx.topic, topic = await _topic_dict(practice.topic_id)
        if topic is not None:
            ctx.sources.extend(topic_sources(topic))
        if req.question_index is not None and req.question_index < len(practice.question_data or []):
            item = practice.question_data[req.question_index]
            ctx.question_index = req.question_index
            ctx.question = {
                "text": item.get("question"),
                "choices": [f"{LETTERS[i]}. {c}" for i, c in enumerate(item.get("choices") or [])],
                "correct_answer": item.get("correct_answer"),
                "explanation": item.get("explanation"),
                "note": "AI-generated private practice question (validated, not an official CMA Clash item).",
            }
            resolved = resolve_student_answer(req.student_answer, item.get("choices") or [])
            if resolved:
                ctx.question["student_answer"] = resolved

    elif req.context_type == "study_card" and req.study_card:
        card = req.study_card
        choices = [c[:500] for c in card.choices]
        ctx.question = {
            "text": card.question,
            "choices": [f"{LETTERS[i]}. {c}" for i, c in enumerate(choices)],
            "correct_answer": card.correct_answer,
            "explanation": card.explanation,
            "student_answer": resolve_student_answer(req.student_answer, choices),
            "note": "From a CMA Clash static study bank, sent by the browser. Verify claims against sources.",
        }
        if card.category:
            ctx.topic = None
            ctx.question["category"] = card.category
        if card.source_url and card.source_url.startswith("https://"):
            ctx.sources.append(
                Source(
                    source_type="question_reference",
                    source_id=f"card:{card.source_url}",
                    title=card.source_title or "Study bank reference",
                    url=card.source_url,
                    snippet="Reference listed for this study-bank question.",
                    untrusted=True,
                    score=4.0,
                )
            )

    # Certification / topic hints for general conversations.
    if ctx.topic is None and req.topic_slug and req.context_type in ("general", "certification"):
        topic = await Topic.objects.get_or_none(slug=req.topic_slug)
        if topic is not None:
            ctx.topic = {"id": str(topic.id), "slug": topic.slug, "name": topic.name, "description": topic.description}
            ctx.sources.extend(topic_sources(topic))
    if ctx.certification is None and req.certification_slug:
        cert = await Certification.objects.get_or_none(slug=req.certification_slug)
        if cert is not None:
            ctx.certification = {"id": str(cert.id), "slug": cert.slug, "name": cert.name}
    return ctx


def context_request_from_storage(data: dict | None, conv_context_type: str) -> ContextRequest:
    """The conversation stores the context *request* (references only).

    Context is rebuilt and re-authorized on every message, so a live question
    that has since closed unlocks the full explanation, and access revoked in the
    meantime (quiz made private) is respected.
    """
    data = dict(data or {})
    data.setdefault("context_type", conv_context_type or "general")
    try:
        return ContextRequest.model_validate(data)
    except Exception:
        return ContextRequest(context_type="general")
