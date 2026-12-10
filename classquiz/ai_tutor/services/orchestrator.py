# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""One tutoring turn: context → retrieval → model (with tools) → validation → persistence.

Yields plain dict events that the API turns into Server-Sent Events:

* ``status``    {code, label}          short progress labels (never model reasoning)
* ``delta``     {text}                 incremental answer text
* ``replace``   {text}                 final cleaned text when validation changed it
* ``citations`` {items}                validated sources actually cited
* ``done``      {message}              persisted assistant message
* ``error``     {code, message}
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Awaitable, Callable

from classquiz.ai_tutor.config import RuntimeConfig
from classquiz.ai_tutor.learning.weakness_detection import learning_profile, personalization_summary
from classquiz.ai_tutor.providers.base import ChatMessage, ChatRequest, ProviderError, Usage
from classquiz.ai_tutor.retrieval.citation_manager import SourceSet
from classquiz.ai_tutor.retrieval.retrieval_pipeline import retrieve
from classquiz.ai_tutor.services import prompt_manager
from classquiz.ai_tutor.services.context_builder import TutorContext
from classquiz.ai_tutor.services.conversation_manager import (
    conversation_messages,
    history_for_prompt,
    maybe_summarize,
    title_from_text,
    touch,
)
from classquiz.ai_tutor.services.model_router import NoRouteAvailable, Route, candidate_routes, stream_with_failover
from classquiz.ai_tutor.services.response_validator import URGENT_NOTICE, needs_urgent_notice, validate_response
from classquiz.ai_tutor.services.usage_tracker import record_usage
from classquiz.ai_tutor.tools.executor import execute_tool_call
from classquiz.ai_tutor.tools.registry import ToolContext, available_tools
from classquiz.config import redis
from classquiz.db.ai_models import AIConversation, AIMessage, AIMessageCitation, AIStudentPreference
from classquiz.db.models import User

LOGGER = logging.getLogger(__name__)

CANCEL_KEY = "ai_tutor:cancel:{}"
DisconnectCheck = Callable[[], Awaitable[bool]]


async def request_cancel(conversation_id: uuid.UUID) -> None:
    await redis.set(CANCEL_KEY.format(conversation_id), "1", ex=120)


async def _cancelled(conversation_id: uuid.UUID, is_disconnected: DisconnectCheck | None) -> bool:
    if is_disconnected is not None:
        try:
            if await is_disconnected():
                return True
        except Exception:
            pass
    try:
        return bool(await redis.get(CANCEL_KEY.format(conversation_id)))
    except Exception:
        return False


@dataclass
class TurnState:
    text: str = ""
    usage: Usage = field(default_factory=Usage)
    route: Route | None = None
    first_token_ms: int | None = None
    tool_audit: list[dict[str, Any]] = field(default_factory=list)
    cancelled: bool = False


def _citation_out(c: AIMessageCitation) -> dict[str, Any]:
    return {
        "marker": c.marker,
        "source_type": c.source_type,
        "source_id": c.source_id,
        "title": c.source_title,
        "url": c.source_url,
        "section": c.section,
        "page_number": c.page_number,
        "snippet": (c.snippet or "")[:400],
        "retrieved_at": c.retrieved_at.isoformat() if c.retrieved_at else None,
    }


def message_out(msg: AIMessage, citations: list[AIMessageCitation] | None = None) -> dict[str, Any]:
    meta = msg.meta or {}
    return {
        "id": str(msg.id),
        "role": msg.role,
        "content": msg.content,
        "status": msg.status,
        "model": msg.model,
        "provider": msg.provider,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
        "citations": [_citation_out(c) for c in (citations or [])],
        "action": meta.get("action"),
        "protected": bool(meta.get("protected")),
    }


async def _personalization(user: User) -> tuple[dict | None, str]:
    pref = await AIStudentPreference.objects.get_or_none(user_id=user.id)
    complexity = pref.explanation_complexity if pref else "standard"
    if pref is not None and not pref.personalization_enabled:
        return None, complexity
    try:
        profile = await learning_profile(user.id)
    except Exception as exc:
        LOGGER.debug("learning profile unavailable: %s", exc)
        return None, complexity
    summary = personalization_summary(profile)
    if not any(summary.values()):
        return None, complexity
    return summary, complexity


def _build_messages(
    *,
    ctx: TutorContext,
    mode: str,
    action: str | None,
    complexity: str,
    personalization: dict | None,
    summary: str | None,
    history: list[ChatMessage],
    source_set: SourceSet,
    user_text: str,
    voice: bool = False,
) -> list[ChatMessage]:
    system = [prompt_manager.system_prompt(complexity), prompt_manager.mode_prompt(mode)]
    if voice:
        system.append(prompt_manager.voice_prompt())
    instruction = prompt_manager.action_instruction(action, ctx.protected)
    if instruction:
        system.append(instruction)
    messages = [ChatMessage(role="system", content="\n\n".join(system))]
    messages.append(
        ChatMessage(role="system", content=prompt_manager.context_prompt(ctx.to_prompt_dict(), personalization))
    )
    if summary:
        messages.append(ChatMessage(role="system", content=f"Summary of earlier conversation:\n{summary}"))
    messages.extend(history)
    messages.append(ChatMessage(role="system", content=source_set.prompt_block()))
    messages.append(ChatMessage(role="user", content=user_text))
    return messages


async def _with_status(coro, queue: asyncio.Queue) -> AsyncIterator[dict]:
    """Run ``coro`` while relaying status events it pushes to ``queue``. Yields events, then the result."""
    task = asyncio.ensure_future(coro)
    while True:
        getter = asyncio.ensure_future(queue.get())
        done, _ = await asyncio.wait({task, getter}, return_when=asyncio.FIRST_COMPLETED)
        if getter in done:
            yield getter.result()
            if task.done() and queue.empty():
                break
            continue
        getter.cancel()
        while not queue.empty():
            yield queue.get_nowait()
        break
    yield {"type": "_result", "value": task.result()}


async def run_turn(
    *,
    user: User,
    conversation: AIConversation,
    ctx: TutorContext,
    cfg: RuntimeConfig,
    user_text: str,
    display_text: str,
    action: str | None = None,
    mode: str | None = None,
    regenerate: bool = False,
    voice: bool = False,
    is_disconnected: DisconnectCheck | None = None,
) -> AsyncIterator[dict[str, Any]]:
    started = time.monotonic()
    mode = mode or conversation.tutoring_mode or "explain"
    await redis.delete(CANCEL_KEY.format(conversation.id))

    # 1. Persist the student's message (regeneration reuses the existing one).
    history_rows = await conversation_messages(conversation)
    if regenerate:
        while history_rows and history_rows[-1].role == "assistant":
            await history_rows.pop().delete()
        if not history_rows or history_rows[-1].role != "user":
            yield {"type": "error", "code": "nothing_to_regenerate", "message": "There is no message to regenerate."}
            return
        user_row = history_rows.pop()
        user_text = (user_row.meta or {}).get("prompt") or user_row.content
        action = (user_row.meta or {}).get("action")
    else:
        user_row = await AIMessage(
            conversation=conversation.id,
            role="user",
            content=display_text,
            meta={"action": action, "prompt": user_text if user_text != display_text else None},
        ).save()
        if not history_rows and conversation.title in ("", "New conversation"):
            await touch(conversation, title=title_from_text(display_text))
    yield {"type": "user_message", "message": message_out(user_row)}

    routes = candidate_routes(cfg)
    if not routes:
        yield {"type": "error", "code": "provider_unavailable", "message": "The AI tutor is not available right now."}
        return

    # 2. Retrieval (status labels are relayed while it runs).
    queue: asyncio.Queue = asyncio.Queue()

    async def on_status(code: str, label: str) -> None:
        await queue.put({"type": "status", "code": code, "label": label})

    yield {"type": "status", "code": "preparing", "label": "Preparing explanation"}
    retrieval = None
    async for event in _with_status(retrieve(user_text, ctx, cfg, on_status=on_status), queue):
        if event["type"] == "_result":
            retrieval = event["value"]
        else:
            yield event
    source_set = retrieval.source_set

    personalization, complexity = await _personalization(user)
    messages = _build_messages(
        ctx=ctx,
        mode=mode,
        action=action,
        complexity=complexity,
        personalization=personalization,
        summary=conversation.summary,
        history=history_for_prompt(conversation, history_rows),
        source_set=source_set,
        user_text=user_text,
        voice=voice,
    )

    tool_ctx = ToolContext(
        user=user, tutor_context=ctx, config=cfg, source_set=source_set, conversation_id=conversation.id
    )
    tools = {} if ctx.protected or cfg.max_tool_iterations <= 0 else await available_tools(tool_ctx)
    state = TurnState()
    buffer_output = ctx.protected  # validate before showing anything during an active assessment

    if not regenerate and needs_urgent_notice(user_text):
        state.text = URGENT_NOTICE
        yield {"type": "delta", "text": URGENT_NOTICE}

    def on_route(route: Route) -> None:
        state.route = route

    error: ProviderError | None = None
    try:
        for iteration in range(cfg.max_tool_iterations + 1):
            use_tools = bool(tools) and iteration < cfg.max_tool_iterations
            request = ChatRequest(
                messages=messages,
                model=routes[0].model,
                temperature=cfg.temperature,
                max_output_tokens=(
                    600 if ctx.protected else (min(900, cfg.max_output_tokens) if voice else cfg.max_output_tokens)
                ),
                tools=[spec.openai_schema() for spec in tools.values()] if use_tools else None,
                session_id=str(conversation.id),
                user_ref=uuid.uuid5(uuid.NAMESPACE_URL, f"cmaclash:{user.id}").hex[:16],
            )
            pending_calls = None
            round_text = ""
            async for event in stream_with_failover(routes, request, on_route=on_route):
                if event.type == "delta":
                    if state.first_token_ms is None:
                        state.first_token_ms = int((time.monotonic() - started) * 1000)
                    round_text += event.text
                    state.text += event.text
                    if not buffer_output:
                        yield {"type": "delta", "text": event.text}
                    if await _cancelled(conversation.id, is_disconnected):
                        state.cancelled = True
                        break
                elif event.type == "tool_calls":
                    pending_calls = event.tool_calls
                elif event.type == "done" and event.usage:
                    state.usage.add(event.usage)
            if state.cancelled or not pending_calls:
                break
            # Tool round: record the assistant's call, run each tool server-side, feed results back.
            messages.append(ChatMessage(role="assistant", content=round_text or None, tool_calls=pending_calls))
            for call in pending_calls:
                spec = tools.get(call.name)
                yield {"type": "status", "code": "tool", "label": spec.status_label if spec else "Working"}
                result = await execute_tool_call(call, tools, tool_ctx)
                messages.append(ChatMessage(role="tool", content=result, tool_call_id=call.id, name=call.name))
            if await _cancelled(conversation.id, is_disconnected):
                state.cancelled = True
                break
    except (ProviderError, NoRouteAvailable) as exc:
        error = exc
    latency_ms = int((time.monotonic() - started) * 1000)
    route = state.route or routes[0]

    if error is not None and not state.text.strip():
        await record_usage(
            user_id=user.id,
            provider=route.provider,
            model=route.model,
            usage=state.usage,
            purpose="chat",
            latency_ms=latency_ms,
            conversation_id=conversation.id,
            status_text="error",
            error=str(error),
        )
        yield {
            "type": "error",
            "code": "provider_unavailable",
            "message": "The AI tutor couldn't answer right now. Please try again in a moment.",
        }
        return

    # 3. Validate citations / answer leaks, then persist.
    validated = validate_response(state.text, ctx, source_set)
    if buffer_output:
        yield {"type": "delta", "text": validated.text}
    elif validated.text != state.text.strip():
        yield {"type": "replace", "text": validated.text}

    status_text = "cancelled" if state.cancelled else ("error" if error else "complete")
    assistant = await AIMessage(
        conversation=conversation.id,
        role="assistant",
        content=validated.text,
        model=route.model,
        provider=route.provider,
        input_tokens=state.usage.input_tokens,
        output_tokens=state.usage.output_tokens,
        status=status_text,
        meta={
            "action": action,
            "mode": mode,
            "voice": voice,
            "protected": ctx.protected,
            "tools": tool_ctx.audit,
            "retrieval": {
                "sources": len(source_set),
                "internal_hits": retrieval.internal_hits,
                "external_hits": retrieval.external_hits,
                "sufficient": retrieval.sufficient,
            },
            "removed_citation_markers": validated.removed_markers,
            "leak_blocked": validated.leak_blocked,
            "latency_ms": latency_ms,
            "first_token_ms": state.first_token_ms,
        },
    ).save()
    citation_rows = []
    for src in validated.citations:
        citation_rows.append(
            await AIMessageCitation(
                message=assistant.id,
                marker=src.marker,
                source_type=src.source_type,
                source_id=src.source_id[:200],
                source_title=src.title[:300],
                section=(src.section or None) and src.section[:300],
                page_number=src.page_number,
                source_url=src.url if src.url and src.url.startswith(("https://", "http://")) else None,
                snippet=src.snippet[:1500],
            ).save()
        )
    await record_usage(
        user_id=user.id,
        provider=route.provider,
        model=route.model,
        usage=state.usage,
        purpose="chat",
        latency_ms=latency_ms,
        first_token_ms=state.first_token_ms,
        conversation_id=conversation.id,
        status_text=status_text if status_text != "complete" else "ok",
        error=str(error) if error else None,
    )
    await touch(conversation)
    out = message_out(assistant, citation_rows)
    yield {"type": "citations", "items": out["citations"]}
    yield {"type": "done", "message": out}

    task = asyncio.create_task(maybe_summarize(conversation, user.id))
    _background.add(task)
    task.add_done_callback(_background.discard)


_background: set[asyncio.Task] = set()
