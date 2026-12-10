# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Keep the tutor's per-question Meilisearch index in sync with the public question bank."""

from __future__ import annotations

import asyncio
import logging

from classquiz.ai_tutor.retrieval.cache import invalidate_all
from classquiz.ai_tutor.retrieval.search import question_corpus, question_index_name, reset_corpus_cache
from classquiz.config import meilisearch

LOGGER = logging.getLogger(__name__)

FILTERABLE = ["certification_id", "topic_id", "difficulty", "quiz_id"]
SEARCHABLE = ["question", "choices", "explanation", "quiz_title"]


async def sync_question_index() -> int:
    """Rebuild the question index from public quizzes. Returns the number of documents sent."""
    reset_corpus_cache()
    docs = [d.to_meili() for d in await question_corpus(force=True)]
    index_name = question_index_name()

    def _sync() -> None:
        try:
            meilisearch.get_index(index_name)
        except Exception:
            meilisearch.create_index(index_name, {"primaryKey": "id"})
        index = meilisearch.index(index_name)
        index.update_filterable_attributes(FILTERABLE)
        index.update_searchable_attributes(SEARCHABLE)
        index.delete_all_documents()
        for start in range(0, len(docs), 500):
            index.add_documents(docs[start : start + 500], primary_key="id")

    await asyncio.wait_for(asyncio.to_thread(_sync), timeout=60)
    await invalidate_all()
    LOGGER.info("AI tutor question index synced (%d questions)", len(docs))
    return len(docs)


async def sync_question_index_safely() -> None:
    try:
        await sync_question_index()
    except Exception as exc:
        LOGGER.warning("AI tutor question index not synced (%s); the database fallback will be used.", exc)
