# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Pick provider/model routes and fail over between them.

One inexpensive default model handles everything. The secondary route is only
used when the primary fails, and the multimodal route only for image input.
Longer questions never escalate to more expensive models.
"""

from __future__ import annotations

import dataclasses
import logging
from dataclasses import dataclass
from typing import AsyncIterator

from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.providers.base import (
    ChatProvider,
    ChatRequest,
    ChatResult,
    ProviderError,
    StreamEvent,
)
from classquiz.ai_tutor.providers.provider_registry import get_provider, normalize_provider_name

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class Route:
    provider: str
    model: str


class NoRouteAvailable(ProviderError):
    pass


def candidate_routes(cfg: RuntimeConfig, *, has_image: bool = False) -> list[Route]:
    pairs: list[tuple[str | None, str | None]] = []
    if has_image:
        pairs.append((cfg.multimodal_provider, cfg.multimodal_model))
    pairs.append((cfg.default_provider, cfg.default_model))
    pairs.append((cfg.secondary_provider, cfg.secondary_model))
    routes: list[Route] = []
    for provider, model in pairs:
        name = normalize_provider_name(provider)
        if not name or not model:
            continue
        route = Route(name, model)
        if route in routes:
            continue
        try:
            if not get_provider(name).is_configured():
                continue
        except ProviderError:
            continue
        routes.append(route)
    return routes


def _provider(route: Route) -> ChatProvider:
    return get_provider(route.provider)


async def chat_with_failover(routes: list[Route], request: ChatRequest) -> tuple[ChatResult, Route]:
    if not routes:
        raise NoRouteAvailable("No configured AI provider is available")
    last_error: ProviderError | None = None
    for route in routes:
        try:
            result = await _provider(route).chat(dataclasses.replace(request, model=route.model))
            return result, route
        except ProviderError as exc:
            LOGGER.warning("AI provider %s/%s failed: %s", route.provider, route.model, exc)
            last_error = exc
            # A 4xx that is not retryable (bad request, auth) on the primary still falls over:
            # the secondary may have different credentials or model support.
            continue
    raise last_error or NoRouteAvailable("All AI providers failed")


async def stream_with_failover(routes: list[Route], request: ChatRequest, on_route=None) -> AsyncIterator[StreamEvent]:
    """Stream from the first route that works. Failover only happens before any text is emitted."""
    if not routes:
        raise NoRouteAvailable("No configured AI provider is available")
    last_error: ProviderError | None = None
    for route in routes:
        emitted = False
        try:
            if on_route is not None:
                on_route(route)
            async for event in _provider(route).stream(dataclasses.replace(request, model=route.model)):
                if event.type == "delta":
                    emitted = True
                yield event
            return
        except ProviderError as exc:
            LOGGER.warning("AI provider %s/%s stream failed: %s", route.provider, route.model, exc)
            last_error = exc
            if emitted:
                raise
            continue
    raise last_error or NoRouteAvailable("All AI providers failed")
