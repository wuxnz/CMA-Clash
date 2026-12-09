# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Provider-independent types for chat model calls."""

from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Literal


class ProviderError(Exception):
    """A provider call failed.

    ``retryable`` marks transient failures (timeouts, 429, 5xx) that may succeed
    on retry or on the secondary provider. ``status`` is the HTTP status if any.
    """

    def __init__(self, message: str, *, retryable: bool = False, status: int | None = None):
        super().__init__(message)
        self.retryable = retryable
        self.status = status


class ProviderNotConfigured(ProviderError):
    def __init__(self, provider: str):
        super().__init__(f"AI provider '{provider}' is not configured", retryable=False)


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: str  # raw JSON string as returned by the model


@dataclass
class ChatMessage:
    role: Literal["system", "user", "assistant", "tool"]
    content: str | list[dict[str, Any]] | None = None
    tool_calls: list[ToolCall] | None = None
    tool_call_id: str | None = None
    name: str | None = None

    def to_openai(self) -> dict[str, Any]:
        data: dict[str, Any] = {"role": self.role}
        if self.content is not None or self.role != "assistant":
            data["content"] = self.content if self.content is not None else ""
        if self.tool_calls:
            data["tool_calls"] = [
                {"id": tc.id, "type": "function", "function": {"name": tc.name, "arguments": tc.arguments}}
                for tc in self.tool_calls
            ]
        if self.tool_call_id:
            data["tool_call_id"] = self.tool_call_id
        if self.name and self.role == "tool":
            data["name"] = self.name
        return data


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0

    def add(self, other: "Usage") -> None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens
        self.cached_tokens += other.cached_tokens


@dataclass
class ChatRequest:
    messages: list[ChatMessage]
    model: str
    temperature: float = 0.4
    max_output_tokens: int = 2048
    tools: list[dict[str, Any]] | None = None
    json_schema: dict[str, Any] | None = None  # request structured JSON output
    json_mode: bool = False
    session_id: str | None = None  # stable per conversation (prompt caching / routing)
    user_ref: str | None = None  # opaque, non-identifying user reference
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class ChatResult:
    content: str
    tool_calls: list[ToolCall]
    usage: Usage
    model: str
    provider: str
    finish_reason: str | None = None


@dataclass
class StreamEvent:
    """One incremental piece of a streamed response."""

    type: Literal["delta", "tool_calls", "done"]
    text: str = ""
    tool_calls: list[ToolCall] | None = None
    usage: Usage | None = None
    finish_reason: str | None = None
    model: str | None = None


class ChatProvider(abc.ABC):
    name: str

    @abc.abstractmethod
    def is_configured(self) -> bool: ...

    @abc.abstractmethod
    async def chat(self, request: ChatRequest) -> ChatResult: ...

    @abc.abstractmethod
    def stream(self, request: ChatRequest) -> AsyncIterator[StreamEvent]: ...

    async def list_models(self) -> list[dict[str, Any]]:
        return []
