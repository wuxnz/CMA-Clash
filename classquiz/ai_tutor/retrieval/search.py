# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Search existing CMA Clash content: question bank, topic study guides, approved knowledge chunks.

The question bank uses a dedicated Meilisearch index (one document per question,
filterable by certification, topic, difficulty and quiz) next to the existing
quiz-level ``cmaclash`` index. When Meilisearch is unreachable, an in-process
scan of public quizzes is used instead, so the tutor still works.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass
from typing import Any

from classquiz.ai_tutor.retrieval.reranker import expand_query, lexical_score
from classquiz.ai_tutor.retrieval.sources import Source
from classquiz.config import meilisearch, settings as get_settings
from classquiz.db.ai_models import KnowledgeChunk, KnowledgeDocument
from classquiz.db.cma_models import Topic
from classquiz.db.models import Quiz

LOGGER = logging.getLogger(__name__)

QUESTION_INDEX_SUFFIX = "_tutor_questions"
_CORPUS_TTL_SEC = 600.0
_corpus_cache: tuple[float, list["QuestionDoc"]] | None = None


def question_index_name() -> str:
    return f"{get_settings().meilisearch_index}{QUESTION_INDEX_SUFFIX}"


@dataclass
class QuestionDoc:
    id: str
    quiz_id: str
    quiz_title: str
    question_index: int
    question: str
    choices: list[str]
    correct_answer: str
    explanation: str
    references: list[str]
    certification_id: str
    topic_id: str
    difficulty: str

    def to_meili(self) -> dict[str, Any]:
        return self.__dict__.copy()

    def text(self) -> str:
        return f"{self.question} {' '.join(self.choices)} {self.explanation}"


def _choice_text(answer: Any) -> tuple[str, bool]:
    if isinstance(answer, dict):
        return str(answer.get("answer", "")), bool(answer.get("right"))
    return str(getattr(answer, "answer", "")), bool(getattr(answer, "right", False))


def quiz_to_docs(quiz: Quiz) -> list[QuestionDoc]:
    docs: list[QuestionDoc] = []
    for idx, raw in enumerate(quiz.questions or []):
        q = raw if isinstance(raw, dict) else raw.model_dump()
        answers = q.get("answers")
        choices: list[str] = []
        correct: list[str] = []
        if isinstance(answers, list):
            for a in answers:
                text, right = _choice_text(a)
                choices.append(text)
                if right:
                    correct.append(text)
        docs.append(
            QuestionDoc(
                id=f"{quiz.id.hex}-{idx}",
                quiz_id=str(quiz.id),
                quiz_title=quiz.title,
                question_index=idx,
                question=str(q.get("question") or ""),
                choices=choices,
                correct_answer="; ".join(correct),
                explanation=str(q.get("explanation") or ""),
                references=[str(r) for r in (q.get("references") or [])],
                certification_id=str(quiz.certification_id or ""),
                topic_id=str(quiz.topic_id or ""),
                difficulty=str(quiz.difficulty or ""),
            )
        )
    return docs


async def question_corpus(force: bool = False) -> list[QuestionDoc]:
    """All questions of public CMA Clash quizzes (cached in-process)."""
    global _corpus_cache
    now = time.monotonic()
    if not force and _corpus_cache is not None and now - _corpus_cache[0] < _CORPUS_TTL_SEC:
        return _corpus_cache[1]
    quizzes = await Quiz.objects.filter(public=True).exclude(certification_id=None).all()
    docs: list[QuestionDoc] = []
    for quiz in quizzes:
        docs.extend(quiz_to_docs(quiz))
    _corpus_cache = (now, docs)
    return docs


def reset_corpus_cache() -> None:
    global _corpus_cache
    _corpus_cache = None


def _doc_to_source(doc: QuestionDoc, score: float, include_answers: bool) -> Source:
    snippet = doc.question
    if doc.choices:
        snippet += "\nChoices: " + " | ".join(doc.choices)
    if include_answers:
        if doc.correct_answer:
            snippet += f"\nAnswer: {doc.correct_answer}"
        if doc.explanation:
            snippet += f"\nExplanation: {doc.explanation}"
    url = next((r for r in doc.references if r.startswith("https://")), None)
    return Source(
        source_type="quiz_question",
        source_id=f"quiz:{doc.quiz_id}:q{doc.question_index}",
        title=f"{doc.quiz_title}, question {doc.question_index + 1}",
        snippet=snippet,
        url=url,
        publisher="CMA Clash question bank",
        score=score,
    )


def _meili_filter(certification_id, topic_id, difficulty, exclude_quiz_ids) -> str | None:
    parts = []
    if certification_id:
        parts.append(f'certification_id = "{certification_id}"')
    if topic_id:
        parts.append(f'topic_id = "{topic_id}"')
    if difficulty:
        parts.append(f'difficulty = "{difficulty}"')
    for qid in exclude_quiz_ids or []:
        parts.append(f'quiz_id != "{qid}"')
    return " AND ".join(parts) or None


async def _meili_question_search(query: str, limit: int, flt: str | None) -> list[QuestionDoc] | None:
    def _search():
        params: dict[str, Any] = {"limit": limit}
        if flt:
            params["filter"] = flt
        return meilisearch.index(question_index_name()).search(query, params)

    try:
        result = await asyncio.wait_for(asyncio.to_thread(_search), timeout=2.0)
    except Exception as exc:
        LOGGER.debug("Meilisearch question search unavailable: %s", exc)
        return None
    hits = result.get("hits") if isinstance(result, dict) else getattr(result, "hits", None)
    out = []
    for hit in hits or []:
        try:
            out.append(QuestionDoc(**{k: hit[k] for k in QuestionDoc.__dataclass_fields__}))
        except (KeyError, TypeError):
            continue
    return out


async def search_questions(
    query: str,
    *,
    certification_id: uuid.UUID | str | None = None,
    topic_id: uuid.UUID | str | None = None,
    difficulty: str | None = None,
    exclude_quiz_ids: list[str] | None = None,
    include_answers: bool = True,
    limit: int = 5,
) -> list[Source]:
    if not query.strip():
        return []
    cert = str(certification_id) if certification_id else None
    topic = str(topic_id) if topic_id else None
    candidates = await _meili_question_search(
        query, limit * 3, _meili_filter(cert, topic, difficulty, exclude_quiz_ids)
    )
    if not candidates:
        excluded = set(exclude_quiz_ids or [])
        candidates = [
            d
            for d in await question_corpus()
            if (not cert or d.certification_id == cert)
            and (not topic or d.topic_id == topic)
            and (not difficulty or d.difficulty == difficulty)
            and d.quiz_id not in excluded
        ]
    terms = expand_query(query)
    scored = [(lexical_score(terms, d.text(), d.question), d) for d in candidates]
    scored = [row for row in scored if row[0] > 0]
    scored.sort(key=lambda row: -row[0])
    return [_doc_to_source(d, s, include_answers) for s, d in scored[:limit]]


async def search_study_guides(query: str, *, certification_id=None, topic_id=None, limit: int = 4) -> list[Source]:
    from classquiz.ai_tutor.services.context_builder import topic_sources

    qs = Topic.objects
    if topic_id:
        qs = qs.filter(id=topic_id)
    elif certification_id:
        qs = qs.filter(certification=certification_id)
    topics = await qs.all()
    terms = expand_query(query)
    sources = []
    for topic in topics:
        for src in topic_sources(topic):
            score = lexical_score(terms, src.snippet, f"{src.title} {topic.name}")
            if score > 0:
                src.score = score
                sources.append(src)
    sources.sort(key=lambda s: -s.score)
    return sources[:limit]


async def search_knowledge(query: str, *, certification_id=None, topic_id=None, limit: int = 4) -> list[Source]:
    terms = expand_query(query)
    if not terms:
        return []
    docs_qs = KnowledgeDocument.objects.filter(verification_status="approved")
    docs = await docs_qs.all()
    if not docs:
        return []
    allowed = {
        d.id: d
        for d in docs
        if (not certification_id or d.certification_id in (None, certification_id))
        and (not topic_id or d.topic_id in (None, topic_id))
    }
    if not allowed:
        return []
    # Approved study documents are a small, curated set: score their chunks in Python.
    chunks = await KnowledgeChunk.objects.filter(document__id__in=list(allowed.keys())).limit(2000).all()
    sources = []
    for chunk in chunks:
        doc_id = chunk.document.id if chunk.document else None
        doc = allowed.get(doc_id)
        if doc is None:
            continue
        score = lexical_score(terms, chunk.content, chunk.section or "")
        if score <= 0:
            continue
        sources.append(
            Source(
                source_type="knowledge",
                source_id=f"chunk:{chunk.id}",
                title=doc.title,
                snippet=chunk.content[:1500],
                url=doc.source_url,
                section=chunk.section,
                page_number=chunk.page_number,
                publisher=doc.source,
                score=score,
            )
        )
    sources.sort(key=lambda s: -s.score)
    return sources[:limit]
