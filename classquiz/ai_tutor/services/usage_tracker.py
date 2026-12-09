# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Usage accounting, cost estimates and Redis-backed per-user limits."""

from __future__ import annotations

import hashlib
import logging
import uuid
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta

from fastapi import HTTPException, status

from classquiz.ai_tutor.config import RuntimeConfig, model_prices
from classquiz.ai_tutor.providers.base import Usage
from classquiz.ai_tutor.providers.provider_registry import get_provider
from classquiz.config import redis
from classquiz.db.ai_models import AIUsage

LOGGER = logging.getLogger(__name__)

ACTIVE_TTL_SEC = 180  # safety expiry if a worker dies mid-generation
DEDUPE_TTL_SEC = 15


def _today() -> str:
    return date.today().isoformat()


def _keys(user_id: uuid.UUID) -> dict[str, str]:
    day = _today()
    return {
        "messages": f"ai_tutor:usage:{user_id}:{day}:messages",
        "spend": f"ai_tutor:usage:{user_id}:{day}:spend_micro",
        "minute": f"ai_tutor:usage:{user_id}:minute:{datetime.now().strftime('%Y%m%d%H%M')}",
        "active": f"ai_tutor:active:{user_id}",
    }


def _too_many(code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail={"code": code, "message": message})


def estimate_cost(provider: str, model: str, usage: Usage) -> float:
    try:
        if getattr(get_provider(provider), "subscription", False):
            return 0.0  # flat subscription (OpenCode Go): no marginal per-token cost
    except Exception:
        pass
    prices = model_prices()
    price = prices.get(model) or prices.get(f"{provider}:{model}")
    if not price:
        return 0.0
    billable_input = max(0, usage.input_tokens - usage.cached_tokens) + usage.cached_tokens * 0.25
    return round((billable_input * price[0] + usage.output_tokens * price[1]) / 1_000_000, 6)


async def check_limits(user_id: uuid.UUID, cfg: RuntimeConfig, *, counts_as_message: bool = True) -> None:
    keys = _keys(user_id)
    minute = await redis.incr(keys["minute"])
    if minute == 1:
        await redis.expire(keys["minute"], 70)
    if minute > cfg.per_minute_user_limit:
        raise _too_many("ai_rate_limited", "You're sending messages too quickly. Wait a moment and try again.")
    if counts_as_message:
        used = int(await redis.get(keys["messages"]) or 0)
        if cfg.daily_user_limit and used >= cfg.daily_user_limit:
            raise _too_many("ai_daily_limit", "You've reached today's AI tutor limit. It resets tomorrow.")
    if cfg.daily_user_spend_limit_usd > 0:
        spent = int(await redis.get(keys["spend"]) or 0) / 1_000_000
        if spent >= cfg.daily_user_spend_limit_usd:
            raise _too_many("ai_spend_limit", "You've reached today's AI tutor limit. It resets tomorrow.")


async def count_message(user_id: uuid.UUID) -> None:
    key = _keys(user_id)["messages"]
    n = await redis.incr(key)
    if n == 1:
        await redis.expire(key, 2 * 86400)


async def acquire_slot(user_id: uuid.UUID, cfg: RuntimeConfig) -> None:
    """Limit concurrent generations per user (released by ``release_slot``; expires as a safety net)."""
    key = _keys(user_id)["active"]
    active = await redis.incr(key)
    await redis.expire(key, ACTIVE_TTL_SEC)
    if active > cfg.max_concurrent_requests:
        await redis.decr(key)
        raise _too_many("ai_concurrency", "Another answer is still being generated. Wait for it to finish.")


async def release_slot(user_id: uuid.UUID) -> None:
    key = _keys(user_id)["active"]
    try:
        left = await redis.decr(key)
        if left <= 0:
            await redis.delete(key)
    except Exception as exc:
        LOGGER.warning("Could not release AI generation slot: %s", exc)


@asynccontextmanager
async def generation_slot(user_id: uuid.UUID, cfg: RuntimeConfig):
    await acquire_slot(user_id, cfg)
    try:
        yield
    finally:
        await release_slot(user_id)


async def reject_duplicate(user_id: uuid.UUID, scope: str, content: str) -> None:
    digest = hashlib.sha256(f"{scope}:{content.strip()}".encode()).hexdigest()[:24]
    ok = await redis.set(f"ai_tutor:dedupe:{user_id}:{digest}", "1", ex=DEDUPE_TTL_SEC, nx=True)
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": "ai_duplicate", "message": "That message is already being answered."},
        )


async def record_usage(
    *,
    user_id: uuid.UUID | None,
    provider: str,
    model: str,
    usage: Usage,
    purpose: str,
    latency_ms: int,
    first_token_ms: int | None = None,
    conversation_id: uuid.UUID | None = None,
    status_text: str = "ok",
    error: str | None = None,
) -> AIUsage:
    cost = estimate_cost(provider, model, usage)
    row = await AIUsage(
        user_id=user_id,
        conversation_id=conversation_id,
        purpose=purpose,
        provider=provider,
        model=model,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        cached_tokens=usage.cached_tokens,
        estimated_cost=cost,
        latency_ms=latency_ms,
        first_token_ms=first_token_ms,
        status=status_text,
        error=(error or "")[:1000] or None,
    ).save()
    if user_id and cost > 0:
        key = _keys(user_id)["spend"]
        try:
            await redis.incrby(key, int(cost * 1_000_000))
            await redis.expire(key, 2 * 86400)
        except Exception as exc:
            LOGGER.warning("Could not record AI spend: %s", exc)
    return row


async def user_usage_summary(user_id: uuid.UUID, cfg: RuntimeConfig) -> dict:
    keys = _keys(user_id)
    used = int(await redis.get(keys["messages"]) or 0)
    since = datetime.now() - timedelta(days=30)
    rows = await AIUsage.objects.filter(user_id=user_id, created_at__gte=since).all()
    return {
        "messages_today": used,
        "daily_limit": cfg.daily_user_limit,
        "remaining_today": max(0, cfg.daily_user_limit - used) if cfg.daily_user_limit else None,
        "last_30_days": {
            "requests": len(rows),
            "input_tokens": sum(r.input_tokens for r in rows),
            "output_tokens": sum(r.output_tokens for r in rows),
            "estimated_cost_usd": round(sum(r.estimated_cost for r in rows), 4),
        },
    }
