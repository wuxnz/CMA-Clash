# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Redis-backed retrieval cache. Only shared, non-personalized data is cached here."""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

from classquiz.config import redis

LOGGER = logging.getLogger(__name__)

PREFIX = "ai_tutor:cache:"
INTERNAL_TTL_SEC = 3600  # question bank / study guides: invalidated by version bump on reseed
EXTERNAL_TTL_SEC = 7 * 86400  # external medical references
VERSION_KEY = "ai_tutor:cache:version"


def _key(namespace: str, payload: Any, version: str) -> str:
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()[:32]
    return f"{PREFIX}{namespace}:{version}:{digest}"


async def _version() -> str:
    try:
        value = await redis.get(VERSION_KEY)
    except Exception:
        return "0"
    if isinstance(value, bytes):
        value = value.decode()
    return value or "0"


async def cache_get(namespace: str, payload: Any) -> Any | None:
    try:
        raw = await redis.get(_key(namespace, payload, await _version()))
    except Exception as exc:
        LOGGER.debug("retrieval cache get failed: %s", exc)
        return None
    if not raw:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        return None


async def cache_set(namespace: str, payload: Any, value: Any, ttl: int) -> None:
    try:
        await redis.set(_key(namespace, payload, await _version()), json.dumps(value, default=str), ex=ttl)
    except Exception as exc:
        LOGGER.debug("retrieval cache set failed: %s", exc)


async def invalidate_all() -> None:
    """Bump the cache version (old keys expire on their own TTL)."""
    try:
        await redis.incr(VERSION_KEY)
    except Exception as exc:
        LOGGER.warning("retrieval cache invalidation failed: %s", exc)
