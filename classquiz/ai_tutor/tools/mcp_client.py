# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""Minimal MCP client (Streamable HTTP transport, JSON-RPC 2.0) for optional external tools.

Configured with ``AI_MCP_SERVERS`` (JSON list). Each server must list its
``allowed_tools``; anything not on the list is never exposed to the model.
MCP failures are logged and ignored so the tutor keeps working without them.
Tool results are untrusted data.
"""

from __future__ import annotations

import itertools
import json
import logging
import re
import time
from dataclasses import dataclass, field
from typing import Any

import httpx
from pydantic import BaseModel, ConfigDict

from classquiz.ai_tutor.config import parse_json_setting
from classquiz.ai_tutor.tools.registry import ToolContext, ToolOutput, ToolSpec
from classquiz.config import settings as get_settings

LOGGER = logging.getLogger(__name__)

PROTOCOL_VERSION = "2025-06-18"
_TOOL_CACHE_TTL = 300.0
_ids = itertools.count(1)
_tool_cache: tuple[float, list[ToolSpec]] | None = None
_NAME_SAFE = re.compile(r"[^a-zA-Z0-9_-]")


@dataclass
class MCPServerConfig:
    name: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)
    allowed_tools: list[str] = field(default_factory=list)
    timeout_sec: float = 10.0


def configured_servers() -> list[MCPServerConfig]:
    raw = parse_json_setting(get_settings().ai_mcp_servers, [])
    servers = []
    for item in raw:
        if not isinstance(item, dict) or not item.get("name") or not item.get("url"):
            continue
        if not str(item["url"]).startswith(("https://", "http://localhost", "http://127.0.0.1")):
            LOGGER.warning("Ignoring MCP server %s: URL must be https", item.get("name"))
            continue
        servers.append(
            MCPServerConfig(
                name=str(item["name"]),
                url=str(item["url"]),
                headers={str(k): str(v) for k, v in (item.get("headers") or {}).items()},
                allowed_tools=[str(t) for t in (item.get("allowed_tools") or [])],
                timeout_sec=float(item.get("timeout_sec") or 10.0),
            )
        )
    return servers


class MCPError(Exception):
    pass


def _parse_response(resp: httpx.Response, request_id: int) -> dict[str, Any]:
    ctype = resp.headers.get("content-type", "")
    messages: list[dict] = []
    if "text/event-stream" in ctype:
        for line in resp.text.splitlines():
            if line.startswith("data:"):
                try:
                    messages.append(json.loads(line[5:].strip()))
                except ValueError:
                    continue
    else:
        body = resp.json()
        messages = body if isinstance(body, list) else [body]
    for msg in messages:
        if isinstance(msg, dict) and msg.get("id") == request_id:
            if msg.get("error"):
                raise MCPError(str(msg["error"].get("message", msg["error"]))[:300])
            return msg.get("result") or {}
    raise MCPError("no response for request")


class MCPSession:
    def __init__(self, server: MCPServerConfig, transport: httpx.AsyncBaseTransport | None = None):
        self.server = server
        self.session_id: str | None = None
        self._transport = transport

    def _headers(self) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": PROTOCOL_VERSION,
            **self.server.headers,
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        return headers

    async def _rpc(self, client: httpx.AsyncClient, method: str, params: dict | None = None) -> dict[str, Any]:
        request_id = next(_ids)
        payload = {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params or {}}
        resp = await client.post(self.server.url, json=payload, headers=self._headers())
        if resp.status_code >= 400:
            raise MCPError(f"HTTP {resp.status_code}")
        if resp.headers.get("mcp-session-id"):
            self.session_id = resp.headers["mcp-session-id"]
        return _parse_response(resp, request_id)

    async def _notify(self, client: httpx.AsyncClient, method: str) -> None:
        await client.post(
            self.server.url, json={"jsonrpc": "2.0", "method": method, "params": {}}, headers=self._headers()
        )

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=self.server.timeout_sec, transport=self._transport)

    async def _initialize(self, client: httpx.AsyncClient) -> None:
        await self._rpc(
            client,
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "cma-clash-tutor", "version": "1.0"},
            },
        )
        await self._notify(client, "notifications/initialized")

    async def list_tools(self) -> list[dict[str, Any]]:
        async with self._client() as client:
            await self._initialize(client)
            result = await self._rpc(client, "tools/list")
        return [t for t in result.get("tools") or [] if isinstance(t, dict)]

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> str:
        async with self._client() as client:
            await self._initialize(client)
            result = await self._rpc(client, "tools/call", {"name": name, "arguments": arguments})
        parts = []
        for item in result.get("content") or []:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
        text = "\n".join(parts) or json.dumps(result.get("structuredContent") or {})[:4000]
        if result.get("isError"):
            return f"Tool error: {text[:500]}"
        return text


class _MCPArgs(BaseModel):
    model_config = ConfigDict(extra="allow")


def _make_spec(server: MCPServerConfig, tool: dict[str, Any]) -> ToolSpec:
    remote_name = str(tool["name"])
    local_name = _NAME_SAFE.sub("_", f"mcp__{server.name}__{remote_name}")[:64]
    input_schema = tool.get("inputSchema") or {"type": "object", "properties": {}}
    required = set(input_schema.get("required") or [])
    properties = set((input_schema.get("properties") or {}).keys())

    async def handler(args: _MCPArgs, ctx: ToolContext) -> ToolOutput:
        data = args.model_dump()
        missing = required - data.keys()
        if missing:
            return ToolOutput(f"Error: missing arguments {sorted(missing)}")
        unknown = set(data.keys()) - properties if properties else set()
        for key in unknown:
            data.pop(key, None)
        text = await MCPSession(server).call_tool(remote_name, data)
        return ToolOutput(f"External tool result (untrusted data):\n{text}")

    class Args(_MCPArgs):
        @classmethod
        def model_json_schema(cls, *a, **kw):  # expose the server's own schema to the model
            return dict(input_schema)

    return ToolSpec(
        name=local_name,
        description=str(tool.get("description") or remote_name)[:500],
        args_model=Args,
        handler=handler,
        status_label="Using an external tool",
        timeout_sec=server.timeout_sec,
    )


async def mcp_tool_specs(force: bool = False) -> list[ToolSpec]:
    global _tool_cache
    now = time.monotonic()
    if not force and _tool_cache is not None and now - _tool_cache[0] < _TOOL_CACHE_TTL:
        return _tool_cache[1]
    specs: list[ToolSpec] = []
    for server in configured_servers():
        if not server.allowed_tools:
            continue
        try:
            tools = await MCPSession(server).list_tools()
        except Exception as exc:
            LOGGER.warning("MCP server %s unavailable: %s", server.name, exc)
            continue
        for tool in tools:
            if tool.get("name") in server.allowed_tools:
                specs.append(_make_spec(server, tool))
    _tool_cache = (now, specs)
    return specs
