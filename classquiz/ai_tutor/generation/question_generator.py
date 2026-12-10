# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Generate grounded, validated, private practice questions."""

from __future__ import annotations

import json
import logging
import re
import time
import uuid

from fastapi import HTTPException

from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.generation.question_validator import (
    ItemReport,
    is_high_risk,
    resolve_references,
    structural_issues,
    verdict_issues,
)
from classquiz.ai_tutor.providers.base import ChatMessage, ChatRequest, ProviderError
from classquiz.ai_tutor.retrieval.citation_manager import SourceSet
from classquiz.ai_tutor.retrieval.search import search_knowledge, search_questions, search_study_guides
from classquiz.ai_tutor.schemas.practice import (
    GENERATION_JSON_SCHEMA,
    GeneratedBatch,
    GeneratedQuestion,
    PracticeGenerateIn,
    VerifierBatch,
    VerifierVerdict,
)
from classquiz.ai_tutor.services import prompt_manager
from classquiz.ai_tutor.services.model_router import candidate_routes, chat_with_failover
from classquiz.ai_tutor.services.usage_tracker import record_usage
from classquiz.ai_tutor.services.context_builder import topic_sources
from classquiz.db.ai_models import AIGeneratedPractice
from classquiz.db.cma_models import Certification, Topic
from classquiz.db.models import User

LOGGER = logging.getLogger(__name__)

FORMAT_LABELS = {
    "multiple_choice": "multiple-choice (single best answer)",
    "true_false": "true/false",
    "short_answer": "short-answer",
}
_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def parse_json_object(text: str) -> dict:
    cleaned = _FENCE.sub("", text.strip())
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object in model output")
    return json.loads(cleaned[start : end + 1])


async def _resolve_scope(body: PracticeGenerateIn) -> tuple[Certification | None, Topic | None]:
    topic = None
    cert = None
    if body.topic_slug:
        topic = await Topic.objects.get_or_none(slug=body.topic_slug)
        if topic is None:
            raise HTTPException(status_code=404, detail="topic not found")
        cert_ref = getattr(topic, "certification", None)
        cert_id = cert_ref.id if hasattr(cert_ref, "id") else cert_ref
        if cert_id:
            cert = await Certification.objects.get_or_none(id=cert_id)
    if body.certification_slug and cert is None:
        cert = await Certification.objects.get_or_none(slug=body.certification_slug)
        if cert is None:
            raise HTTPException(status_code=404, detail="certification not found")
    if topic is None and cert is None:
        raise HTTPException(status_code=422, detail="Choose a certification or topic.")
    return cert, topic


async def _grounding_sources(body: PracticeGenerateIn, cert, topic) -> SourceSet:
    query = body.focus or (topic.name if topic else cert.name)
    source_set = SourceSet()
    if topic is not None:
        source_set.extend(topic_sources(topic)[:4])
    source_set.extend(await search_study_guides(query, certification_id=cert.id if cert else None, limit=2))
    source_set.extend(
        await search_questions(
            query,
            certification_id=cert.id if cert else None,
            topic_id=topic.id if topic else None,
            include_answers=True,
            limit=4,
        )
    )
    source_set.extend(
        await search_knowledge(
            query, certification_id=cert.id if cert else None, topic_id=topic.id if topic else None, limit=3
        )
    )
    return source_set


async def _model_json(routes, messages, cfg: RuntimeConfig, user: User, purpose: str, schema=None) -> dict:
    started = time.monotonic()
    request = ChatRequest(
        messages=messages,
        model=routes[0].model,
        temperature=0.5 if purpose == "practice_generation" else 0.0,
        max_output_tokens=min(cfg.max_output_tokens, 4096),
        json_schema=schema,
        json_mode=schema is None,
        session_id=f"{purpose}-{user.id}",
    )
    result, route = await chat_with_failover(routes, request)
    await record_usage(
        user_id=user.id,
        provider=route.provider,
        model=route.model,
        usage=result.usage,
        purpose=purpose,
        latency_ms=int((time.monotonic() - started) * 1000),
    )
    return parse_json_object(result.content)


async def _verify(routes, cfg, user, questions: list[GeneratedQuestion], source_set: SourceSet) -> list:
    items = []
    for i, q in enumerate(questions):
        entry = {"number": i + 1, "question": q.question}
        if q.choices:
            entry["choices"] = q.choices
        items.append(entry)
    messages = [
        ChatMessage(role="system", content=prompt_manager.load("verify_question")),
        ChatMessage(role="system", content=source_set.prompt_block()),
        ChatMessage(role="user", content=json.dumps({"questions": items}, ensure_ascii=False)),
    ]
    try:
        data = await _model_json(routes, messages, cfg, user, "practice_verification")
        verdicts = VerifierBatch.model_validate(data).verdicts
    except (ProviderError, ValueError) as exc:
        LOGGER.warning("Practice verification failed: %s", exc)
        return [None] * len(questions)
    out: list[VerifierVerdict | None] = list(verdicts[: len(questions)])
    out += [None] * (len(questions) - len(out))
    return out


async def generate_practice(user: User, body: PracticeGenerateIn, cfg: RuntimeConfig) -> AIGeneratedPractice:
    cert, topic = await _resolve_scope(body)
    source_set = await _grounding_sources(body, cert, topic)
    if len(source_set) == 0:
        raise HTTPException(
            status_code=422,
            detail="There isn't enough approved study material for this topic to generate grounded questions yet.",
        )
    routes = candidate_routes(cfg)
    if not routes:
        raise HTTPException(status_code=503, detail="The AI tutor is not available right now.")
    requested = body.count + min(3, max(1, body.count // 2))  # extra drafts so rejections don't leave gaps
    prompt = prompt_manager.render(
        "practice_generation",
        count=requested,
        format_label=FORMAT_LABELS[body.question_format],
        certification=cert.name if cert else "allied health",
        topic=(topic.name if topic else cert.name) + (f" (focus: {body.focus})" if body.focus else ""),
        difficulty=body.difficulty,
    )
    messages = [
        ChatMessage(role="system", content=prompt_manager.system_prompt("standard")),
        ChatMessage(role="system", content=source_set.prompt_block()),
        ChatMessage(role="user", content=prompt),
    ]
    try:
        data = await _model_json(routes, messages, cfg, user, "practice_generation", schema=GENERATION_JSON_SCHEMA)
    except ProviderError as exc:
        LOGGER.warning("Practice generation failed: %s", exc)
        raise HTTPException(status_code=503, detail="The AI tutor couldn't generate questions right now.")
    except ValueError:
        raise HTTPException(status_code=502, detail="The AI returned questions in an unexpected format. Try again.")

    drafts: list[GeneratedQuestion] = []
    reports: list[ItemReport] = []
    raw_items = data.get("questions") if isinstance(data, dict) else None
    for i, raw in enumerate(raw_items or []):
        try:
            drafts.append(GeneratedQuestion.model_validate(raw))
        except Exception as exc:
            reports.append(ItemReport(index=i, ok=False, issues=[f"schema: {str(exc)[:120]}"]))
    try:
        GeneratedBatch(questions=drafts)
    except Exception:
        drafts = []

    candidates = []
    for i, q in enumerate(drafts):
        high_risk = is_high_risk(q, topic.name if topic else "")
        issues = structural_issues(q, body.question_format, source_set, strict=high_risk)
        report = ItemReport(index=i, ok=not issues, issues=issues, high_risk=high_risk)
        reports.append(report)
        if report.ok:
            candidates.append((q, report))

    verdicts = await _verify(routes, cfg, user, [q for q, _ in candidates], source_set) if candidates else []
    accepted: list[dict] = []
    for (q, report), verdict in zip(candidates, verdicts):
        issues = verdict_issues(q, verdict, body.question_format)
        if issues:
            report.ok = False
            report.issues.extend(issues)
            continue
        if len(accepted) >= body.count:
            continue
        accepted.append(
            {
                "id": uuid.uuid4().hex[:12],
                "question": q.question,
                "choices": q.choices,
                "correct_answer": q.correct_answer,
                "explanation": q.explanation,
                "incorrect_explanations": q.incorrect_explanations,
                "certification_slug": cert.slug if cert else None,
                "topic_slug": topic.slug if topic else None,
                "difficulty": q.difficulty,
                "format": body.question_format,
                "references": resolve_references(q, source_set),
                "high_risk": report.high_risk,
            }
        )

    status = "validated" if len(accepted) >= body.count else ("partial" if accepted else "rejected")
    practice = await AIGeneratedPractice(
        user_id=user.id,
        certification_id=cert.id if cert else None,
        topic_id=topic.id if topic else None,
        difficulty=body.difficulty,
        question_format=body.question_format,
        question_data=accepted,
        validation_status=status,
        validation_report={
            "requested": body.count,
            "drafted": len(raw_items or []),
            "accepted": len(accepted),
            "items": [{"index": r.index, "ok": r.ok, "issues": r.issues, "high_risk": r.high_risk} for r in reports],
        },
    ).save()
    return practice
