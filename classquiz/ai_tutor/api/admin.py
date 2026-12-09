# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Site-admin configuration, analytics, review queues and knowledge base management.

Provider credentials are environment-only: admins see whether a provider is
configured, never the key.
"""

from __future__ import annotations

import uuid
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timedelta
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from classquiz.ai_tutor.config import (
    EDITABLE_FIELDS,
    get_runtime_config,
    reset_runtime_overrides,
    save_runtime_overrides,
    validate_settings,
)
from classquiz.ai_tutor.ingestion.indexer import sync_question_index
from classquiz.ai_tutor.ingestion.source_manager import (
    VERIFICATION_STATUSES,
    create_document,
    replace_chunks,
    set_status,
)
from classquiz.ai_tutor.providers.base import ProviderError
from classquiz.ai_tutor.providers.provider_registry import KNOWN_PROVIDERS, get_provider, provider_status
from classquiz.ai_tutor.services.model_router import candidate_routes
from classquiz.auth import get_site_admin_user
from classquiz.db.ai_models import (
    AIConversation,
    AIDiscrepancyFlag,
    AIGeneratedPractice,
    AIMessage,
    AIMessageCitation,
    AIMessageFeedback,
    AIUsage,
    KnowledgeChunk,
    KnowledgeDocument,
)
from classquiz.db.models import User

router = APIRouter()


class ConfigUpdate(BaseModel):
    changes: dict[str, Any]


@router.get("/admin/config")
async def get_config(_: User = Depends(get_site_admin_user)):
    cfg = await get_runtime_config(use_cache=False)
    return {
        "config": asdict(cfg),
        "editable_fields": sorted(EDITABLE_FIELDS),
        "providers": provider_status(),
        "active_routes": [asdict(r) for r in candidate_routes(cfg)],
        "problems": validate_settings(),
    }


@router.put("/admin/config")
async def update_config(body: ConfigUpdate, _: User = Depends(get_site_admin_user)):
    unknown = set(body.changes) - EDITABLE_FIELDS
    if unknown:
        raise HTTPException(status_code=422, detail=f"Not editable: {', '.join(sorted(unknown))}")
    for key in ("default_provider", "secondary_provider", "multimodal_provider"):
        value = body.changes.get(key)
        if value and value not in KNOWN_PROVIDERS:
            raise HTTPException(status_code=422, detail=f"{key} must be one of {', '.join(KNOWN_PROVIDERS)}")
    cfg = await save_runtime_overrides(body.changes)
    return {"config": asdict(cfg), "active_routes": [asdict(r) for r in candidate_routes(cfg)]}


@router.delete("/admin/config")
async def reset_config(_: User = Depends(get_site_admin_user)):
    cfg = await reset_runtime_overrides()
    return {"config": asdict(cfg)}


@router.get("/admin/models")
async def provider_models(provider: str, _: User = Depends(get_site_admin_user)):
    """Live model catalog from the provider, to verify configured model ids."""
    if provider not in KNOWN_PROVIDERS:
        raise HTTPException(status_code=404, detail="unknown provider")
    try:
        models = await get_provider(provider).list_models()
    except ProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return {"provider": provider, "models": [{"id": m.get("id"), "name": m.get("name")} for m in models]}


@router.get("/admin/provider-usage")
async def provider_usage(_: User = Depends(get_site_admin_user)):
    """OpenCode Go subscription meters (rolling 5 h, weekly, monthly)."""
    provider = get_provider("opencode_go")
    if not provider.is_configured():
        return {"opencode_go": None}
    try:
        return {"opencode_go": await provider.subscription_usage()}
    except ProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc))


def _avg(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 1) if values else None


@router.get("/admin/analytics")
async def analytics(days: int = Query(30, ge=1, le=365), _: User = Depends(get_site_admin_user)):
    since = datetime.now() - timedelta(days=days)
    usage = await AIUsage.objects.filter(created_at__gte=since).all()
    chat = [u for u in usage if u.purpose == "chat"]
    ok_chat = [u for u in chat if u.status == "ok"]
    users = {u.user_id for u in chat if u.user_id}
    conversations = await AIConversation.objects.filter(created_at__gte=since).all()
    assistant_msgs = await AIMessage.objects.filter(created_at__gte=since, role="assistant").all()
    cited_ids = {
        c.message.id
        for c in await AIMessageCitation.objects.filter(retrieved_at__gte=since).all()
        if c.message is not None
    }
    retrieval_ok = [m for m in assistant_msgs if ((m.meta or {}).get("retrieval") or {}).get("sources")]
    tool_counter: Counter = Counter()
    for m in assistant_msgs:
        for entry in (m.meta or {}).get("tools") or []:
            tool_counter[entry.get("tool")] += 1
    feedback = await AIMessageFeedback.objects.filter(created_at__gte=since).all()
    practice = await AIGeneratedPractice.objects.filter(created_at__gte=since).all()
    submitted = [p for p in practice if p.score_total]
    total_cost = sum(u.estimated_cost for u in usage)
    return {
        "days": days,
        "interactions": len(chat),
        "active_users": len(users),
        "conversations": len(conversations),
        "conversations_per_student": round(len(conversations) / len(users), 2) if users else 0,
        "avg_latency_ms": _avg([u.latency_ms for u in ok_chat]),
        "avg_first_token_ms": _avg([u.first_token_ms for u in ok_chat if u.first_token_ms is not None]),
        "avg_input_tokens": _avg([u.input_tokens for u in ok_chat]),
        "avg_output_tokens": _avg([u.output_tokens for u in ok_chat]),
        "total_estimated_cost_usd": round(total_cost, 4),
        "cost_per_interaction_usd": round(sum(u.estimated_cost for u in chat) / len(chat), 6) if chat else 0,
        "cost_per_student_usd": round(total_cost / len(users), 4) if users else 0,
        "model_distribution": dict(Counter(f"{u.provider}/{u.model}" for u in usage)),
        "purpose_distribution": dict(Counter(u.purpose for u in usage)),
        "failed_generations": sum(1 for u in usage if u.status == "error"),
        "error_rate": round(sum(1 for u in chat if u.status == "error") / len(chat), 4) if chat else 0,
        "retrieval_success_rate": round(len(retrieval_ok) / len(assistant_msgs), 3) if assistant_msgs else None,
        "citation_coverage": round(len(cited_ids) / len(assistant_msgs), 3) if assistant_msgs else None,
        "tool_usage": dict(tool_counter),
        "feedback": {
            "helpful": sum(1 for f in feedback if f.rating > 0),
            "not_helpful": sum(1 for f in feedback if f.rating < 0),
        },
        "practice": {
            "sessions": len(practice),
            "submitted": len(submitted),
            "avg_score_percent": _avg([100 * (p.score_correct or 0) / p.score_total for p in submitted]),
            "validation": dict(Counter(p.validation_status for p in practice)),
        },
    }


@router.get("/admin/errors")
async def provider_errors(limit: int = Query(50, ge=1, le=200), _: User = Depends(get_site_admin_user)):
    rows = await AIUsage.objects.filter(status="error").order_by(AIUsage.created_at.desc()).limit(limit).all()
    return [
        {
            "at": r.created_at.isoformat(),
            "provider": r.provider,
            "model": r.model,
            "purpose": r.purpose,
            "error": r.error,
        }
        for r in rows
    ]


@router.get("/admin/feedback")
async def list_feedback(
    only_negative: bool = True,
    reviewed: bool = False,
    limit: int = Query(50, ge=1, le=200),
    _: User = Depends(get_site_admin_user),
):
    qs = AIMessageFeedback.objects.filter(reviewed=reviewed)
    if only_negative:
        qs = qs.filter(rating=-1)
    rows = await qs.order_by(AIMessageFeedback.created_at.desc()).limit(limit).all()
    out = []
    for f in rows:
        msg = await AIMessage.objects.get_or_none(id=f.message_id)
        out.append(
            {
                "id": str(f.id),
                "rating": f.rating,
                "reason": f.reason,
                "comment": f.comment,
                "created_at": f.created_at.isoformat(),
                "message": {
                    "id": str(f.message_id),
                    "content": msg.content if msg else None,
                    "model": msg.model if msg else None,
                },
            }
        )
    return out


@router.post("/admin/feedback/{feedback_id}/review")
async def review_feedback(feedback_id: uuid.UUID, _: User = Depends(get_site_admin_user)):
    row = await AIMessageFeedback.objects.get_or_none(id=feedback_id)
    if row is None:
        raise HTTPException(status_code=404, detail="feedback not found")
    await row.update(reviewed=True)
    return {"ok": True}


class DiscrepancyUpdate(BaseModel):
    status: Literal["open", "resolved", "dismissed"]
    resolution_note: str | None = Field(default=None, max_length=2000)


@router.get("/admin/discrepancies")
async def list_discrepancies(
    status: Literal["open", "resolved", "dismissed"] = "open", _: User = Depends(get_site_admin_user)
):
    rows = await AIDiscrepancyFlag.objects.filter(status=status).order_by(AIDiscrepancyFlag.created_at.desc()).all()
    return [
        {
            "id": str(r.id),
            "quiz_id": str(r.quiz_id) if r.quiz_id else None,
            "question_index": r.question_index,
            "source": r.source,
            "details": r.details,
            "status": r.status,
            "resolution_note": r.resolution_note,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.patch("/admin/discrepancies/{flag_id}")
async def update_discrepancy(flag_id: uuid.UUID, body: DiscrepancyUpdate, _: User = Depends(get_site_admin_user)):
    row = await AIDiscrepancyFlag.objects.get_or_none(id=flag_id)
    if row is None:
        raise HTTPException(status_code=404, detail="flag not found")
    await row.update(status=body.status, resolution_note=body.resolution_note)
    return {"ok": True}


class KnowledgeIn(BaseModel):
    title: str = Field(min_length=2, max_length=300)
    source: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=20, max_length=500_000)
    content_type: Literal["text/plain", "text/markdown", "text/html"] = "text/markdown"
    source_url: str | None = Field(default=None, max_length=2000)
    license: str | None = Field(default=None, max_length=200)
    version: str | None = Field(default=None, max_length=64)
    certification_id: uuid.UUID | None = None
    topic_id: uuid.UUID | None = None


class KnowledgeUpdate(BaseModel):
    verification_status: str | None = None
    content: str | None = Field(default=None, min_length=20, max_length=500_000)
    content_type: Literal["text/plain", "text/markdown", "text/html"] = "text/markdown"


def _doc_out(d: KnowledgeDocument, chunks: int | None = None) -> dict:
    return {
        "id": str(d.id),
        "title": d.title,
        "source": d.source,
        "source_url": d.source_url,
        "license": d.license,
        "version": d.version,
        "certification_id": str(d.certification_id) if d.certification_id else None,
        "topic_id": str(d.topic_id) if d.topic_id else None,
        "verification_status": d.verification_status,
        "updated_at": d.updated_at.isoformat() if d.updated_at else None,
        "chunks": chunks,
    }


@router.get("/admin/knowledge")
async def list_knowledge(_: User = Depends(get_site_admin_user)):
    docs = await KnowledgeDocument.objects.order_by(KnowledgeDocument.updated_at.desc()).all()
    return [_doc_out(d, await KnowledgeChunk.objects.filter(document=d.id).count()) for d in docs]


@router.post("/admin/knowledge")
async def add_knowledge(body: KnowledgeIn, _: User = Depends(get_site_admin_user)):
    doc, count = await create_document(**body.model_dump())
    return _doc_out(doc, count)


@router.patch("/admin/knowledge/{doc_id}")
async def update_knowledge(doc_id: uuid.UUID, body: KnowledgeUpdate, _: User = Depends(get_site_admin_user)):
    doc = await KnowledgeDocument.objects.get_or_none(id=doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="document not found")
    count = None
    if body.content:
        from classquiz.ai_tutor.ingestion.document_parser import parse_document

        count = await replace_chunks(doc, parse_document(body.content, body.content_type))
        await doc.update(verification_status="pending")  # changed content needs re-approval
    if body.verification_status:
        if body.verification_status not in VERIFICATION_STATUSES:
            raise HTTPException(status_code=422, detail=f"status must be one of {VERIFICATION_STATUSES}")
        await set_status(doc, body.verification_status)
    return _doc_out(doc, count)


@router.delete("/admin/knowledge/{doc_id}")
async def delete_knowledge(doc_id: uuid.UUID, _: User = Depends(get_site_admin_user)):
    doc = await KnowledgeDocument.objects.get_or_none(id=doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="document not found")
    await KnowledgeChunk.objects.filter(document=doc.id).delete()
    await doc.delete()
    return {"deleted": True}


@router.post("/admin/reindex")
async def reindex(_: User = Depends(get_site_admin_user)):
    try:
        count = await sync_question_index()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Meilisearch reindex failed: {exc}")
    return {"indexed_questions": count}
