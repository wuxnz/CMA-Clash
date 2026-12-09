# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Chat Completions client for any OpenAI-compatible endpoint (no vendor SDK)."""

from __future__ import annotations

import asyncio
import json
import logging
import random
from typing import Any, AsyncIterator

import httpx

from classquiz.ai_tutor.providers.base import (
    ChatProvider,
    ChatRequest,
    ChatResult,
    ProviderError,
    StreamEvent,
    ToolCall,
    Usage,
)

LOGGER = logging.getLogger(__name__)

USER_AGENT = "cma-clash-tutor/1.0"
RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504, 529}


def _usage_from(raw: dict[str, Any] | None) -> Usage:
    if not raw:
        return Usage()
    details = raw.get("prompt_tokens_details") or {}
    return Usage(
        input_tokens=int(raw.get("prompt_tokens") or raw.get("input_tokens") or 0),
        output_tokens=int(raw.get("completion_tokens") or raw.get("output_tokens") or 0),
        cached_tokens=int(details.get("cached_tokens") or raw.get("cache_read_input_tokens") or 0),
    )


def _error_message(body: str) -> str:
    try:
        data = json.loads(body)
    except ValueError:
        return body[:300]
    err = data.get("error") if isinstance(data, dict) else None
    if isinstance(err, dict):
        return str(err.get("message") or err.get("type") or err)[:300]
    if isinstance(err, str):
        return err[:300]
    return body[:300]


class OpenAICompatibleProvider(ChatProvider):
    """Talks to ``{base_url}/chat/completions`` with a bearer key."""

    def __init__(
        self,
        name: str,
        base_url: str | None,
        api_key: str | None,
        *,
        timeout_sec: float = 60.0,
        max_retries: int = 2,
        extra_headers: dict[str, str] | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.name = name
        self.base_url = (base_url or "").rstrip("/")
        self.api_key = api_key
        self.timeout_sec = timeout_sec
        self.max_retries = max(0, max_retries)
        self.extra_headers = extra_headers or {}
        self._transport = transport

    # -- configuration ---------------------------------------------------------------

    def is_configured(self) -> bool:
        return bool(self.base_url and self.api_key)

    def headers(self, request: ChatRequest | None = None) -> dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
            **self.extra_headers,
        }
        return headers

    def models_url(self) -> str:
        return f"{self.base_url}/models"

    def _client(self) -> httpx.AsyncClient:
        timeout = httpx.Timeout(self.timeout_sec, connect=10.0)
        return httpx.AsyncClient(timeout=timeout, transport=self._transport)

    # -- payload -----------------------------------------------------------------------

    def build_payload(self, request: ChatRequest, *, stream: bool, response_format_level: int = 0) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": request.model,
            "messages": [m.to_openai() for m in request.messages],
            "temperature": request.temperature,
            "max_tokens": request.max_output_tokens,
            "stream": stream,
        }
        if stream:
            payload["stream_options"] = {"include_usage": True}
        if request.tools:
            payload["tools"] = request.tools
            payload["tool_choice"] = "auto"
        if request.user_ref:
            payload["user"] = request.user_ref
        # response_format_level: 0 = json_schema, 1 = json_object, 2 = none (prompt-only JSON)
        if request.json_schema and response_format_level == 0:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "structured_output", "schema": request.json_schema, "strict": True},
            }
        elif (request.json_schema or request.json_mode) and response_format_level <= 1:
            payload["response_format"] = {"type": "json_object"}
        payload.update(request.extra)
        return payload

    # -- retries -----------------------------------------------------------------------

    async def _sleep_backoff(self, attempt: int) -> None:
        await asyncio.sleep(min(8.0, 0.5 * (2**attempt)) + random.uniform(0, 0.25))

    def _raise_for_status(self, status: int, body: str) -> None:
        message = f"{self.name} returned HTTP {status}: {_error_message(body)}"
        raise ProviderError(message, retryable=status in RETRYABLE_STATUS, status=status)

    # -- non-streaming -----------------------------------------------------------------

    async def chat(self, request: ChatRequest) -> ChatResult:
        if not self.is_configured():
            raise ProviderError(f"AI provider '{self.name}' is not configured")
        level = 0
        attempt = 0
        while True:
            payload = self.build_payload(request, stream=False, response_format_level=level)
            try:
                async with self._client() as client:
                    resp = await client.post(
                        f"{self.base_url}/chat/completions", json=payload, headers=self.headers(request)
                    )
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                if attempt < self.max_retries:
                    attempt += 1
                    await self._sleep_backoff(attempt)
                    continue
                raise ProviderError(f"{self.name} request failed: {exc.__class__.__name__}", retryable=True) from exc
            if resp.status_code == 400 and "response_format" in payload and level < 2:
                level += 1  # gateway/model rejected structured output; degrade and rely on validation
                continue
            if resp.status_code >= 400:
                if resp.status_code in RETRYABLE_STATUS and attempt < self.max_retries:
                    attempt += 1
                    await self._sleep_backoff(attempt)
                    continue
                self._raise_for_status(resp.status_code, resp.text)
            data = resp.json()
            choice = (data.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            tool_calls = [
                ToolCall(
                    id=tc.get("id") or f"call_{i}",
                    name=(tc.get("function") or {}).get("name", ""),
                    arguments=(tc.get("function") or {}).get("arguments") or "{}",
                )
                for i, tc in enumerate(message.get("tool_calls") or [])
            ]
            return ChatResult(
                content=message.get("content") or "",
                tool_calls=tool_calls,
                usage=_usage_from(data.get("usage")),
                model=data.get("model") or request.model,
                provider=self.name,
                finish_reason=choice.get("finish_reason"),
            )

    # -- streaming ---------------------------------------------------------------------

    async def stream(self, request: ChatRequest) -> AsyncIterator[StreamEvent]:
        if not self.is_configured():
            raise ProviderError(f"AI provider '{self.name}' is not configured")
        attempt = 0
        while True:
            emitted = False
            try:
                async for event in self._stream_once(request):
                    emitted = True
                    yield event
                return
            except ProviderError as exc:
                # Only retry if nothing reached the caller yet; otherwise text would be duplicated.
                if exc.retryable and not emitted and attempt < self.max_retries:
                    attempt += 1
                    await self._sleep_backoff(attempt)
                    continue
                raise
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                if not emitted and attempt < self.max_retries:
                    attempt += 1
                    await self._sleep_backoff(attempt)
                    continue
                raise ProviderError(
                    f"{self.name} stream failed: {exc.__class__.__name__}", retryable=not emitted
                ) from exc

    async def _stream_once(self, request: ChatRequest) -> AsyncIterator[StreamEvent]:
        payload = self.build_payload(request, stream=True, response_format_level=1 if request.json_schema else 0)
        partial_calls: dict[int, dict[str, str]] = {}
        usage: Usage | None = None
        finish_reason: str | None = None
        model: str | None = None
        async with self._client() as client:
            async with client.stream(
                "POST", f"{self.base_url}/chat/completions", json=payload, headers=self.headers(request)
            ) as resp:
                if resp.status_code >= 400:
                    body = (await resp.aread()).decode("utf-8", "replace")
                    self._raise_for_status(resp.status_code, body)
                async for line in resp.aiter_lines():
                    line = line.strip()
                    if not line or line.startswith(":") or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                    except ValueError:
                        continue
                    if chunk.get("error"):
                        raise ProviderError(f"{self.name} stream error: {_error_message(data_str)}", retryable=False)
                    model = chunk.get("model") or model
                    if chunk.get("usage"):
                        usage = _usage_from(chunk["usage"])
                    for choice in chunk.get("choices") or []:
                        delta = choice.get("delta") or {}
                        text = delta.get("content")
                        if text:
                            yield StreamEvent(type="delta", text=text)
                        for tc in delta.get("tool_calls") or []:
                            idx = int(tc.get("index", 0))
                            slot = partial_calls.setdefault(idx, {"id": "", "name": "", "arguments": ""})
                            if tc.get("id"):
                                slot["id"] = tc["id"]
                            fn = tc.get("function") or {}
                            if fn.get("name"):
                                slot["name"] += fn["name"]
                            if fn.get("arguments"):
                                slot["arguments"] += fn["arguments"]
                        if choice.get("finish_reason"):
                            finish_reason = choice["finish_reason"]
        if partial_calls:
            calls = [
                ToolCall(id=slot["id"] or f"call_{idx}", name=slot["name"], arguments=slot["arguments"] or "{}")
                for idx, slot in sorted(partial_calls.items())
            ]
            yield StreamEvent(type="tool_calls", tool_calls=calls)
        yield StreamEvent(
            type="done", usage=usage or Usage(), finish_reason=finish_reason, model=model or request.model
        )

    # -- catalog -----------------------------------------------------------------------

    async def list_models(self) -> list[dict[str, Any]]:
        if not self.is_configured():
            raise ProviderError(f"AI provider '{self.name}' is not configured")
        async with self._client() as client:
            resp = await client.get(self.models_url(), headers=self.headers())
        if resp.status_code >= 400:
            self._raise_for_status(resp.status_code, resp.text)
        data = resp.json()
        items = data.get("data") if isinstance(data, dict) else data
        return [m for m in (items or []) if isinstance(m, dict)]
