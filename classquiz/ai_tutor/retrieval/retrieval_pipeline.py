# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Retrieval workflow: CMA Clash context → question bank → study content → (only if needed) external."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Awaitable, Callable

from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.retrieval.cache import INTERNAL_TTL_SEC, cache_get, cache_set
from classquiz.ai_tutor.retrieval.citation_manager import SourceSet
from classquiz.ai_tutor.retrieval.reranker import expand_query
from classquiz.ai_tutor.retrieval.search import search_knowledge, search_questions, search_study_guides
from classquiz.ai_tutor.retrieval.sources import Source
from classquiz.ai_tutor.services.context_builder import TutorContext
from classquiz.ai_tutor.tools.medical_search import search_external

LOGGER = logging.getLogger(__name__)

SUFFICIENT_SCORE = 0.9
SUFFICIENT_COUNT = 2
MAX_SOURCES = 8

StatusCallback = Callable[[str, str], Awaitable[None]]


@dataclass
class RetrievalResult:
    source_set: SourceSet
    internal_hits: int = 0
    external_hits: int = 0
    used_external: bool = False
    sufficient: bool = False
    notes: list[str] = field(default_factory=list)


async def _noop(_code: str, _label: str) -> None:
    return None


def is_sufficient(sources: list[Source], ctx: TutorContext) -> bool:
    if any(s.source_type == "question_explanation" for s in ctx.sources):
        return True
    strong = [s for s in sources if s.score >= SUFFICIENT_SCORE]
    return len(strong) >= SUFFICIENT_COUNT or (len(strong) >= 1 and len(sources) >= 3)


async def _internal_search(query: str, ctx: TutorContext) -> list[Source]:
    include_answers = not ctx.protected
    cache_payload = {
        "q": query.lower().strip(),
        "cert": str(ctx.certification_id or ""),
        "topic": str(ctx.topic_id or ""),
        "exclude": sorted(ctx.exclude_quiz_ids),
        "answers": include_answers,
    }
    cached = await cache_get("internal", cache_payload)
    if cached is not None:
        return [Source.from_dict(d) for d in cached]
    results: list[Source] = []
    results += await search_questions(
        query,
        certification_id=ctx.certification_id,
        topic_id=ctx.topic_id,
        exclude_quiz_ids=ctx.exclude_quiz_ids,
        include_answers=include_answers,
        limit=4,
    )
    if ctx.topic_id and len(results) < 2:
        # Topic filter may be too narrow; widen to the certification.
        results += await search_questions(
            query,
            certification_id=ctx.certification_id,
            exclude_quiz_ids=ctx.exclude_quiz_ids,
            include_answers=include_answers,
            limit=3,
        )
    results += await search_study_guides(query, certification_id=ctx.certification_id, topic_id=ctx.topic_id)
    results += await search_knowledge(query, certification_id=ctx.certification_id, topic_id=ctx.topic_id)
    results.sort(key=lambda s: -s.score)
    await cache_set("internal", cache_payload, [s.to_dict() for s in results], INTERNAL_TTL_SEC)
    return results


async def retrieve(
    query: str,
    ctx: TutorContext,
    cfg: RuntimeConfig,
    *,
    on_status: StatusCallback | None = None,
) -> RetrievalResult:
    on_status = on_status or _noop
    source_set = SourceSet()
    # 1. Context sources (existing explanation, references, topic study guide) always come first.
    source_set.extend(sorted(ctx.sources, key=lambda s: -s.score)[:4])
    result = RetrievalResult(source_set=source_set)
    if not cfg.retrieval_enabled:
        result.sufficient = bool(ctx.sources)
        return result

    search_query = query if expand_query(query) else ctx.search_hint()
    if not expand_query(search_query):
        result.sufficient = bool(ctx.sources)
        return result

    await on_status("searching_internal", "Searching study materials")
    try:
        internal = await _internal_search(search_query, ctx)
    except Exception as exc:  # retrieval must never break chat
        LOGGER.warning("Internal retrieval failed: %s", exc)
        internal = []
    for src in internal:
        if len(source_set) >= MAX_SOURCES:
            break
        source_set.add(src)
    result.internal_hits = len(internal)
    result.sufficient = is_sufficient(internal, ctx)

    # 2. External only when internal content is insufficient.
    if not result.sufficient and cfg.external_search_enabled and cfg.approved_external_sources:
        await on_status("searching_external", "Checking medical references")
        try:
            external = await search_external(search_query, cfg.approved_external_sources, limit=3)
        except Exception as exc:
            LOGGER.warning("External retrieval failed: %s", exc)
            external = []
        for src in external:
            if len(source_set) >= MAX_SOURCES + 2:
                break
            source_set.add(src)
        result.external_hits = len(external)
        result.used_external = bool(external)
    return result
