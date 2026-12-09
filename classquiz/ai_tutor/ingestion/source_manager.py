# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Admin-managed knowledge documents. Only approved documents are retrievable."""

from __future__ import annotations

import uuid
from datetime import datetime

from classquiz.ai_tutor.ingestion.chunker import chunk_text
from classquiz.ai_tutor.ingestion.document_parser import parse_document
from classquiz.ai_tutor.retrieval.cache import invalidate_all
from classquiz.db.ai_models import KnowledgeChunk, KnowledgeDocument

VERIFICATION_STATUSES = ("pending", "approved", "rejected", "retired")


async def create_document(
    *,
    title: str,
    source: str,
    content: str,
    content_type: str = "text/markdown",
    source_url: str | None = None,
    license: str | None = None,
    version: str | None = None,
    certification_id: uuid.UUID | None = None,
    topic_id: uuid.UUID | None = None,
) -> tuple[KnowledgeDocument, int]:
    doc = await KnowledgeDocument(
        title=title,
        source=source,
        source_url=source_url,
        license=license,
        version=version,
        certification_id=certification_id,
        topic_id=topic_id,
        verification_status="pending",
    ).save()
    count = await replace_chunks(doc, parse_document(content, content_type))
    return doc, count


async def replace_chunks(doc: KnowledgeDocument, text: str) -> int:
    await KnowledgeChunk.objects.filter(document=doc.id).delete()
    chunks = chunk_text(text)
    for chunk in chunks:
        await KnowledgeChunk(
            document=doc.id, position=chunk.position, content=chunk.content, section=chunk.section
        ).save()
    await doc.update(updated_at=datetime.now())
    await invalidate_all()
    return len(chunks)


async def set_status(doc: KnowledgeDocument, status: str) -> KnowledgeDocument:
    if status not in VERIFICATION_STATUSES:
        raise ValueError(f"status must be one of {VERIFICATION_STATUSES}")
    await doc.update(verification_status=status, updated_at=datetime.now())
    await invalidate_all()
    return doc
