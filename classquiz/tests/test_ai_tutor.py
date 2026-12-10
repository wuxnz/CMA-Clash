# SPDX-FileCopyrightText: 2026 CMA Clash contributors
#
# SPDX-License-Identifier: MPL-2.0

"""AI tutor tests. Model providers are replaced by an in-process OpenAI-compatible mock."""

from __future__ import annotations

import json
import uuid
from typing import Callable

import httpx
import pytest
from fastapi.testclient import TestClient

from classquiz.ai_tutor.generation.question_validator import structural_issues
from classquiz.ai_tutor.ingestion.chunker import chunk_text
from classquiz.ai_tutor.learning.weakness_detection import classify
from classquiz.ai_tutor.providers import provider_registry
from classquiz.ai_tutor.providers.base import ChatMessage, ChatRequest, ProviderError
from classquiz.ai_tutor.providers.opencode_go import OpenCodeGoProvider
from classquiz.ai_tutor.providers.openai_compatible import OpenAICompatibleProvider
from classquiz.ai_tutor.providers.zenmux import ZenMuxProvider
from classquiz.ai_tutor.retrieval.citation_manager import SourceSet, validate_citations
from classquiz.ai_tutor.retrieval.reranker import expand_query
from classquiz.ai_tutor.retrieval.sources import Source
from classquiz.ai_tutor.schemas.practice import GeneratedQuestion
from classquiz.ai_tutor.services.context_builder import TutorContext
from classquiz.ai_tutor.services.response_validator import (
    SAFE_HINT_FALLBACK,
    needs_urgent_notice,
    validate_response,
)

pytestmark = pytest.mark.order("last")


# -- mock OpenAI-compatible endpoint ---------------------------------------------------------


def sse_body(text: str = "", tool_calls: list[dict] | None = None, usage: dict | None = None) -> str:
    chunks = []
    for piece in [text[i : i + 12] for i in range(0, len(text), 12)]:
        chunks.append({"model": "mock", "choices": [{"index": 0, "delta": {"content": piece}}]})
    for i, call in enumerate(tool_calls or []):
        args = json.dumps(call["arguments"])
        chunks.append(
            {
                "choices": [
                    {
                        "index": 0,
                        "delta": {
                            "tool_calls": [
                                {
                                    "index": i,
                                    "id": f"call_{i}",
                                    "type": "function",
                                    "function": {"name": call["name"], "arguments": args[:5]},
                                }
                            ]
                        },
                    }
                ]
            }
        )
        chunks.append(
            {"choices": [{"index": 0, "delta": {"tool_calls": [{"index": i, "function": {"arguments": args[5:]}}]}}]}
        )
    chunks.append(
        {
            "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls" if tool_calls else "stop"}],
            "usage": usage or {"prompt_tokens": 100, "completion_tokens": 20},
        }
    )
    return "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"


class MockLLM:
    """Records requests and answers them with a scripted handler."""

    def __init__(self):
        self.requests: list[dict] = []
        self.headers: list[dict] = []
        self.handler: Callable[[dict, int], httpx.Response] = lambda payload, n: self.text("Hello")

    def text(self, content: str) -> httpx.Response:
        return httpx.Response(200, text=sse_body(content), headers={"content-type": "text/event-stream"})

    def json(self, obj: dict) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "model": "mock",
                "choices": [{"message": {"content": json.dumps(obj)}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 50, "completion_tokens": 50},
            },
        )

    def transport(self) -> httpx.MockTransport:
        def handle(request: httpx.Request) -> httpx.Response:
            payload = json.loads(request.content or b"{}")
            payload["_path"] = request.url.path
            self.requests.append(payload)
            self.headers.append(dict(request.headers))
            return self.handler(payload, len(self.requests))

        return httpx.MockTransport(handle)

    def all_prompt_text(self, index: int = -1) -> str:
        return "\n".join(str(m.get("content") or "") for m in self.requests[index]["messages"])


# -- unit tests ------------------------------------------------------------------------------


def test_citations_only_keep_retrieved_markers():
    sources = SourceSet()
    sources.extend(
        [
            Source(source_type="study_guide", source_id="a", title="Order of draw", snippet="Blood cultures first"),
            Source(source_type="study_guide", source_id="b", title="EDTA", snippet="Lavender top"),
        ]
    )
    check = validate_citations("Cultures go first [S1]. Lavender is EDTA [S2, S7]. Fake [S9].", sources)
    assert "[S9]" not in check.text and "S7" not in check.text
    assert "[S2]" in check.text
    assert [s.marker for s in check.cited] == ["S1", "S2"]
    assert sorted(check.removed_markers) == ["S7", "S9"]


def test_source_set_deduplicates():
    sources = SourceSet()
    first = sources.add(Source(source_type="x", source_id="1", title="t"))
    again = sources.add(Source(source_type="x", source_id="1", title="t"))
    assert first is again and len(sources) == 1 and first.marker == "S1"


def test_query_expansion_uses_medical_synonyms():
    terms = expand_query("How do I read an EKG?")
    assert "ekg" in terms and "ecg" in terms


def test_single_wrong_answer_is_not_weak():
    assert classify(0, 1) == "insufficient_data"
    assert classify(3, 20) == "weak"
    assert classify(19, 20) == "strong"


def test_urgent_notice_only_for_personal_symptoms():
    assert needs_urgent_notice("I have chest pain right now, what should I do?")
    assert not needs_urgent_notice("What are the signs of a stroke for the exam?")


def test_protected_context_blocks_answer_leak():
    ctx = TutorContext(context_type="game_question", protected=True, withheld_answers=["Lavender (EDTA)"])
    out = validate_response("Pick lavender (EDTA), obviously.", ctx, SourceSet())
    assert out.leak_blocked and out.text == SAFE_HINT_FALLBACK
    out = validate_response("The answer is B.", ctx, SourceSet())
    assert out.leak_blocked
    ok = validate_response("Think about which additive prevents clotting by binding calcium.", ctx, SourceSet())
    assert not ok.leak_blocked


def test_generated_question_structure_rules():
    sources = SourceSet()
    sources.add(Source(source_type="study_guide", source_id="a", title="t", snippet="s"))
    good = GeneratedQuestion(
        question="Which tube is drawn first in the order of draw?",
        choices=["Blood culture", "Lavender", "Gray", "Green"],
        correct_answer="Blood culture",
        explanation="Blood cultures are collected first to avoid contamination.",
        incorrect_explanations={"B": "x", "C": "y", "D": "z"},
        references=["S1"],
    )
    assert structural_issues(good, "multiple_choice", sources, strict=True) == []
    bad = good.model_copy(update={"choices": ["Blood culture", "Blood culture", "All of the above", "Gray"]})
    issues = structural_issues(bad, "multiple_choice", sources, strict=False)
    assert "duplicate choices" in issues and "uses all/none of the above" in issues
    fabricated = good.model_copy(update={"references": ["S5"]})
    assert "cites sources that were not retrieved" in structural_issues(fabricated, "multiple_choice", sources, False)


def test_chunker_keeps_sections():
    chunks = chunk_text("# Order of draw\n\n" + ("Blood cultures first. " * 100) + "\n\n# EDTA\n\nLavender top.")
    assert chunks[0].section == "Order of draw"
    assert chunks[-1].section == "EDTA"
    assert all(len(c.content) <= 1200 for c in chunks)


@pytest.mark.asyncio
async def test_provider_streams_text_tool_calls_and_usage():
    llm = MockLLM()
    llm.handler = lambda p, n: httpx.Response(
        200,
        text=sse_body("Hi there", [{"name": "search_study_materials", "arguments": {"query": "order of draw"}}]),
        headers={"content-type": "text/event-stream"},
    )
    provider = OpenAICompatibleProvider("custom", "https://example.test/v1", "k", transport=llm.transport())
    events = [e async for e in provider.stream(ChatRequest(messages=[ChatMessage("user", "hi")], model="m"))]
    assert "".join(e.text for e in events if e.type == "delta") == "Hi there"
    calls = next(e for e in events if e.type == "tool_calls").tool_calls
    assert calls[0].name == "search_study_materials"
    assert json.loads(calls[0].arguments) == {"query": "order of draw"}
    assert events[-1].usage.input_tokens == 100


@pytest.mark.asyncio
async def test_provider_retries_transient_errors():
    llm = MockLLM()
    llm.handler = lambda p, n: httpx.Response(503, json={"error": {"message": "busy"}}) if n == 1 else llm.text("ok")
    provider = OpenAICompatibleProvider(
        "custom", "https://example.test/v1", "k", transport=llm.transport(), max_retries=1
    )
    provider._sleep_backoff = _no_sleep
    events = [e async for e in provider.stream(ChatRequest(messages=[ChatMessage("user", "hi")], model="m"))]
    assert "".join(e.text for e in events if e.type == "delta") == "ok"
    assert len(llm.requests) == 2


@pytest.mark.asyncio
async def test_provider_degrades_structured_output_when_rejected():
    llm = MockLLM()

    def handler(payload, n):
        if payload.get("response_format", {}).get("type") == "json_schema":
            return httpx.Response(400, json={"error": {"message": "response_format not supported"}})
        return llm.json({"ok": True})

    llm.handler = handler
    provider = OpenAICompatibleProvider("custom", "https://example.test/v1", "k", transport=llm.transport())
    result = await provider.chat(
        ChatRequest(messages=[ChatMessage("user", "hi")], model="m", json_schema={"type": "object"})
    )
    assert json.loads(result.content) == {"ok": True}
    assert llm.requests[-1]["response_format"]["type"] == "json_object"


@pytest.mark.asyncio
async def test_auth_errors_are_not_retried():
    llm = MockLLM()
    llm.handler = lambda p, n: httpx.Response(401, json={"error": {"message": "bad key"}})
    provider = OpenAICompatibleProvider("custom", "https://example.test/v1", "k", transport=llm.transport())
    with pytest.raises(ProviderError) as exc:
        [e async for e in provider.stream(ChatRequest(messages=[ChatMessage("user", "hi")], model="m"))]
    assert exc.value.status == 401 and len(llm.requests) == 1


async def _no_sleep(*_a, **_k):
    return None


@pytest.mark.asyncio
async def test_opencode_go_and_zenmux_endpoints():
    llm = MockLLM()
    seen_urls: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen_urls.append(str(request.url))
        llm.headers.append(dict(request.headers))
        if request.url.path.endswith("/models"):
            return httpx.Response(200, json={"data": [{"id": "deepseek-v4.1-flash"}]})
        return llm.text("ok")

    transport = httpx.MockTransport(handle)
    go = OpenCodeGoProvider("go-key", transport=transport)
    request = ChatRequest(messages=[ChatMessage("user", "hi")], model="deepseek-v4.1-flash", session_id="conv-123")
    [e async for e in go.stream(request)]
    assert seen_urls[-1] == "https://opencode.ai/inference/go/openai/v1/chat/completions"
    assert llm.headers[-1]["x-opencode-session"] == "conv-123"
    assert llm.headers[-1]["authorization"] == "Bearer go-key"
    assert llm.headers[-1]["user-agent"].startswith("cma-clash-tutor/")
    models = await go.list_models()
    assert seen_urls[-1] == "https://opencode.ai/inference/go/v1/models" and models[0]["id"] == "deepseek-v4.1-flash"
    assert getattr(go, "subscription") is True

    zen = ZenMuxProvider("zen-key", transport=transport)
    [e async for e in zen.stream(request)]
    assert seen_urls[-1] == "https://zenmux.ai/api/v1/chat/completions"
    assert "x-opencode-session" not in llm.headers[-1]
    assert llm.headers[-1]["authorization"] == "Bearer zen-key"


def test_provider_aliases():
    assert provider_registry.normalize_provider_name("OpenCode-Go") == "opencode_go"
    assert provider_registry.normalize_provider_name("zenmux") == "zenmux"


# -- API tests -------------------------------------------------------------------------------

AI_EMAIL = "ai-tutor-student@example.com"
AI_EMAIL_2 = "ai-tutor-other@example.com"
PASSWORD = "tutor-test-password"


@pytest.fixture(scope="module")
def client():
    from classquiz import app

    with TestClient(app) as tc:
        yield tc
        tc.portal.call(_cleanup_test_data)


async def _cleanup_test_data() -> None:
    """Remove everything this module created so other suites (seed counts, leaderboards) are unaffected."""
    from classquiz.db.ai_models import AIConversation, AIGeneratedPractice, AIMessageFeedback, AIStudentPreference
    from classquiz.db.cma_models import Certification, Topic
    from classquiz.db.models import Quiz, User

    for email in (AI_EMAIL, AI_EMAIL_2):
        user = await User.objects.get_or_none(email=email)
        if user is None:
            continue
        await AIConversation.objects.filter(user_id=user.id).delete()
        await AIGeneratedPractice.objects.filter(user_id=user.id).delete()
        await AIMessageFeedback.objects.filter(user_id=user.id).delete()
        await AIStudentPreference.objects.filter(user_id=user.id).delete()
        await Quiz.objects.filter(user_id=user.id).delete()
        await user.delete()
    await Topic.objects.filter(slug="ai-test-order-of-draw").delete()
    await Certification.objects.filter(slug="ai-test-cert").delete()


@pytest.fixture(scope="module")
def llm():
    return MockLLM()


@pytest.fixture(autouse=True)
def ai_settings(llm, monkeypatch):
    """Enable the tutor with OpenCode Go (primary) and ZenMux (secondary), both pointed at the mock."""
    from classquiz.ai_tutor import config as ai_config
    from classquiz.config import settings

    s = settings()
    for key, value in {
        "ai_tutor_enabled": True,
        "ai_default_provider": "opencode_go",
        "ai_default_model": "deepseek-v4.1-flash",
        "ai_secondary_provider": "zenmux",
        "ai_secondary_model": "z-ai/glm-5.3-flash",
        "opencode_go_api_key": "test-go-key",
        "zenmux_api_key": "test-zen-key",
        "ai_external_search_enabled": False,
        "ai_daily_user_limit": 100,
        "ai_per_minute_user_limit": 1000,
        "ai_max_retries": 0,
    }.items():
        monkeypatch.setattr(s, key, value)
    original_build = provider_registry._build

    def build(name):
        provider = original_build(name)
        provider._transport = llm.transport()
        return provider

    monkeypatch.setattr(provider_registry, "_build", build)
    provider_registry.reset_provider_cache()
    ai_config._cache = None
    yield
    provider_registry.reset_provider_cache()
    ai_config._cache = None


def _run(client: TestClient, coro_fn, *args):
    return client.portal.call(coro_fn, *args)


async def _clear_ai_redis():
    from classquiz.config import redis

    keys = await redis.keys("ai_tutor:*")
    if keys:
        await redis.delete(*keys)


def _login(client: TestClient, email: str) -> None:
    _run(client, _ensure_user, email)
    client.cookies.clear()
    start = client.post("/api/v1/login/start", json={"email": email})
    session_id = start.json()["session_id"]
    resp = client.post(
        f"/api/v1/login/step/1?session_id={session_id}", json={"auth_type": "PASSWORD", "data": PASSWORD}
    )
    assert resp.status_code == 200, resp.text
    client.cookies.update(resp.cookies)


async def _ensure_user(email: str) -> None:
    """Create a verified local user directly (account creation checks e-mail DNS, which tests can't rely on)."""
    from classquiz.auth import get_password_hash
    from classquiz.db.models import User

    if await User.objects.get_or_none(email=email) is None:
        await User(
            email=email,
            username=email.split("@")[0][:30],
            password=get_password_hash(PASSWORD),
            verified=True,
            avatar=b"",
        ).save()


async def _get_user(email: str):
    from classquiz.db.models import User

    return await User.objects.get(email=email)


async def _make_quiz(email: str) -> str:
    from classquiz.db.cma_models import Certification, Topic
    from classquiz.db.models import Quiz, User

    user = await User.objects.get(email=email)
    cert = await Certification.objects.get_or_none(slug="ai-test-cert")
    if cert is None:
        cert = await Certification(slug="ai-test-cert", name="AI Test Phlebotomy").save()
    topic = await Topic.objects.get_or_none(slug="ai-test-order-of-draw")
    if topic is None:
        topic = await Topic(
            slug="ai-test-order-of-draw",
            name="Order of Draw (AI test)",
            certification=cert.id,
            study_content=[
                {
                    "title": "CLSI order of draw",
                    "summary": (
                        "Blood cultures first, then light blue citrate, red/gold serum, "
                        "green heparin, lavender EDTA, gray."
                    ),
                    "url": "https://clsi.org/example",
                    "source": "CLSI",
                }
            ],
        ).save()
    quiz = await Quiz(
        public=True,
        title="AI tutor test quiz",
        description="d",
        user_id=user.id,
        certification_id=cert.id,
        topic_id=topic.id,
        difficulty="intermediate",
        questions=[
            {
                "type": "ABCD",
                "question": "Which tube is collected first in the order of draw?",
                "time": "30",
                "answers": [
                    {"right": False, "answer": "Lavender EDTA"},
                    {"right": True, "answer": "Blood culture bottles"},
                    {"right": False, "answer": "Gray sodium fluoride"},
                    {"right": False, "answer": "Green heparin"},
                ],
                "explanation": "UNIQUE-EXPLANATION-MARKER: blood cultures are drawn first to keep them sterile.",
                "references": ["https://clsi.org/order-of-draw"],
            }
        ],
    ).save()
    return str(quiz.id)


async def _make_game(quiz_id: str, pin: str, current: int, show: bool) -> None:
    from classquiz.config import redis
    from classquiz.db.models import PlayGame, Quiz

    quiz = await Quiz.objects.get(id=uuid.UUID(quiz_id))
    game = PlayGame(
        quiz_id=quiz.id,
        description="",
        user_id=uuid.uuid4(),
        title=quiz.title,
        questions=quiz.questions,
        game_id=uuid.uuid4(),
        game_pin=pin,
        started=True,
        current_question=current,
        question_show=show,
    )
    await redis.set(f"game:{pin}", game.model_dump_json(), ex=600)


async def _delete_test_documents() -> None:
    from classquiz.db.ai_models import KnowledgeDocument

    await KnowledgeDocument.objects.filter(title="Capillary puncture guide").delete()


def _events(resp) -> list[dict]:
    events = []
    for block in resp.text.split("\n\n"):
        for line in block.splitlines():
            if line.startswith("data:"):
                events.append(json.loads(line[5:]))
    return events


def test_disabled_tutor_returns_503_and_leaves_platform_working(client, monkeypatch):
    from classquiz.ai_tutor import config as ai_config
    from classquiz.config import settings

    _login(client, AI_EMAIL)
    monkeypatch.setattr(settings(), "ai_tutor_enabled", False)
    ai_config._cache = None
    resp = client.post("/api/v1/clash/ai/conversations", json={})
    assert resp.status_code == 503
    assert resp.json()["detail"]["code"] == "ai_disabled"
    assert client.get("/api/v1/clash/ai/status").json()["enabled"] is False
    assert client.get("/api/v1/clash/certifications").status_code == 200


def test_chat_streams_and_validates_citations(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    status = client.get("/api/v1/clash/ai/status").json()
    assert status["enabled"] and status["available"]
    conv = client.post("/api/v1/clash/ai/conversations", json={"context": {"context_type": "general"}}).json()
    llm.handler = lambda p, n: llm.text("Cultures come first [S1]. Made-up claim [S42].")
    resp = client.post(
        f"/api/v1/clash/ai/conversations/{conv['id']}/messages",
        json={"content": "What is the CLSI order of draw for blood cultures?"},
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/event-stream")
    events = _events(resp)
    types = [e["type"] for e in events]
    assert "delta" in types and types[-1] == "done"
    done = events[-1]["message"]
    assert "[S42]" not in done["content"]
    assert all(c["marker"] != "S42" for c in done["citations"])
    # OpenCode Go got a stable session header and the provider key never reaches the client.
    assert llm.headers[-1]["x-opencode-session"] == conv["id"]
    assert "test-go-key" not in resp.text

    detail = client.get(f"/api/v1/clash/ai/conversations/{conv['id']}").json()
    assert [m["role"] for m in detail["messages"]] == ["user", "assistant"]
    listing = client.get("/api/v1/clash/ai/conversations").json()
    assert any(c["id"] == conv["id"] for c in listing)

    # Another student cannot read, post to, or delete this conversation.
    _login(client, AI_EMAIL_2)
    assert client.get(f"/api/v1/clash/ai/conversations/{conv['id']}").status_code == 404
    assert (
        client.post(f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "hi"}).status_code == 404
    )
    assert client.delete(f"/api/v1/clash/ai/conversations/{conv['id']}").status_code == 404
    _login(client, AI_EMAIL)
    assert client.delete(f"/api/v1/clash/ai/conversations/{conv['id']}").status_code == 200


def test_quiz_question_context_uses_existing_explanation(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    quiz_id = _run(client, _make_quiz, AI_EMAIL)
    conv = client.post(
        "/api/v1/clash/ai/conversations",
        json={
            "context": {"context_type": "quiz_question", "quiz_id": quiz_id, "question_index": 0, "student_answer": 0}
        },
    )
    assert conv.status_code == 200, conv.text
    body = conv.json()
    assert body["context"]["topic"]["slug"] == "ai-test-order-of-draw"
    assert "UNIQUE-EXPLANATION-MARKER" not in conv.text  # public summary never carries the key
    llm.handler = lambda p, n: llm.text("Blood cultures come first [S1].")
    resp = client.post(
        f"/api/v1/clash/ai/conversations/{body['id']}/messages", json={"action": "explain_mine", "stream": False}
    )
    assert resp.status_code == 200, resp.text
    prompt = llm.all_prompt_text()
    assert "UNIQUE-EXPLANATION-MARKER" in prompt
    assert "Lavender EDTA" in prompt and '"student_was_correct": false' in prompt
    message = resp.json()["message"]
    assert message["citations"][0]["source_type"] == "question_explanation"


def test_live_question_is_protected_until_closed(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    quiz_id = _run(client, _make_quiz, AI_EMAIL)
    _run(client, _make_game, quiz_id, "778899", 0, True)
    conv = client.post(
        "/api/v1/clash/ai/conversations",
        json={"context": {"context_type": "game_question", "game_pin": "778899", "question_index": 0}},
    )
    assert conv.status_code == 200, conv.text
    assert conv.json()["context"]["protected"] is True
    conv_id = conv.json()["id"]

    llm.handler = lambda p, n: llm.text("It's Blood culture bottles, for sure.")
    resp = client.post(f"/api/v1/clash/ai/conversations/{conv_id}/messages", json={"content": "what's the answer?"})
    prompt = llm.all_prompt_text()
    assert "UNIQUE-EXPLANATION-MARKER" not in prompt and "correct_answer" not in prompt
    assert "Blood culture bottles" not in resp.text  # leaked answer replaced before reaching the browser
    assert SAFE_HINT_FALLBACK[:40] in resp.text
    assert "tools" not in llm.requests[-1]

    # Upcoming questions are refused outright.
    upcoming = client.post(
        "/api/v1/clash/ai/conversations",
        json={"context": {"context_type": "game_question", "game_pin": "778899", "question_index": 5}},
    )
    assert upcoming.status_code == 404  # out of range for a one-question game

    # Once the question closes, the same conversation gets the full explanation.
    _run(client, _make_game, quiz_id, "778899", 1, False)
    llm.handler = lambda p, n: llm.text("Now it can be explained [S1].")
    client.post(f"/api/v1/clash/ai/conversations/{conv_id}/messages", json={"content": "explain it now"})
    assert "UNIQUE-EXPLANATION-MARKER" in llm.all_prompt_text()


def test_tool_calls_run_server_side(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    _run(client, _make_quiz, AI_EMAIL)
    conv = client.post(
        "/api/v1/clash/ai/conversations",
        json={"context": {"context_type": "topic", "topic_slug": "ai-test-order-of-draw"}},
    ).json()

    def handler(payload, n):
        if not any(m["role"] == "tool" for m in payload["messages"]):
            return httpx.Response(
                200,
                text=sse_body("", [{"name": "search_study_materials", "arguments": {"query": "blood culture first"}}]),
                headers={"content-type": "text/event-stream"},
            )
        return llm.text("Found it [S1].")

    llm.handler = handler
    resp = client.post(
        f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "Search for order of draw"}
    )
    events = _events(resp)
    assert any(e["type"] == "status" and e["code"] == "tool" for e in events)
    tool_messages = [m for m in llm.requests[-1]["messages"] if m["role"] == "tool"]
    assert tool_messages and "Results" in tool_messages[0]["content"]
    assert events[-1]["type"] == "done"


def test_failover_to_zenmux_when_opencode_go_fails(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    conv = client.post("/api/v1/clash/ai/conversations", json={}).json()

    def handler(payload, n):
        if payload["model"] == "deepseek-v4.1-flash":
            return httpx.Response(500, json={"error": {"message": "upstream down"}})
        return llm.text("Answer from the secondary model.")

    llm.handler = handler
    resp = client.post(
        f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "Define tachycardia", "stream": False}
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["message"]["provider"] == "zenmux"
    assert resp.json()["message"]["model"] == "z-ai/glm-5.3-flash"


def test_daily_limit_and_admin_only_config(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL_2)
    assert client.get("/api/v1/clash/ai/admin/config").status_code == 403
    from classquiz.config import settings

    from classquiz.ai_tutor import config as ai_config

    s = settings()
    s.ai_daily_user_limit = 1
    ai_config._cache = None
    try:
        conv = client.post("/api/v1/clash/ai/conversations", json={}).json()
        llm.handler = lambda p, n: llm.text("ok")
        first = client.post(
            f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "one", "stream": False}
        )
        assert first.status_code == 200
        second = client.post(
            f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "two", "stream": False}
        )
        assert second.status_code == 429
        assert second.json()["detail"]["code"] == "ai_daily_limit"
    finally:
        s.ai_daily_user_limit = 100


def test_practice_generation_is_validated_and_private(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    _run(client, _make_quiz, AI_EMAIL)
    question = {
        "question": "A phlebotomist must collect blood cultures and an EDTA tube. Which is drawn first?",
        "choices": ["Blood cultures", "EDTA tube", "Either order", "Gray top first"],
        "correct_answer": "Blood cultures",
        "explanation": "Sterile blood cultures are collected before additive tubes in the CLSI order of draw.",
        "incorrect_explanations": {"B": "EDTA comes later.", "C": "Order matters.", "D": "Gray is last."},
        "difficulty": "beginner",
        "references": ["S1"],
    }
    bad = {**question, "question": "Pick one of these tubes for the cultures", "correct_answer": "Not a choice"}

    def handler(payload, n):
        system = json.dumps(payload["messages"])
        if "verdicts" in system:
            return llm.json(
                {"verdicts": [{"answer": "Blood cultures", "ambiguous": False, "supported_by_sources": True}]}
            )
        return llm.json({"questions": [question, bad]})

    llm.handler = handler
    resp = client.post(
        "/api/v1/clash/ai/practice/generate",
        json={"topic_slug": "ai-test-order-of-draw", "count": 1, "difficulty": "beginner"},
    )
    assert resp.status_code == 200, resp.text
    practice = resp.json()
    assert practice["question_count"] == 1
    assert "correct_answer" not in practice["questions"][0]  # hidden until submitted
    submitted = client.post(f"/api/v1/clash/ai/practice/{practice['id']}/submit", json={"answers": ["Blood cultures"]})
    assert submitted.status_code == 200
    result = submitted.json()
    assert result["score_correct"] == 1 and result["questions"][0]["correct"] is True
    assert result["questions"][0]["references"][0]["marker"] == "S1"
    assert result["xp_awarded"] == 0  # practice XP is off by default
    assert client.post(f"/api/v1/clash/ai/practice/{practice['id']}/submit", json={"answers": []}).status_code == 409

    _login(client, AI_EMAIL_2)
    assert client.get(f"/api/v1/clash/ai/practice/{practice['id']}").status_code == 404


def test_learning_profile_and_preferences(client):
    _login(client, AI_EMAIL)
    profile = client.get("/api/v1/clash/ai/learning-profile")
    assert profile.status_code == 200 and "summary" in profile.json()
    assert client.get("/api/v1/clash/ai/recommendations").status_code == 200
    prefs = client.put("/api/v1/clash/ai/preferences", json={"explanation_complexity": "simple"}).json()
    assert prefs["explanation_complexity"] == "simple"
    assert client.get("/api/v1/clash/ai/usage").json()["daily_limit"] >= 1
    sugg = client.get("/api/v1/clash/ai/suggestions?topic_slug=ai-test-order-of-draw").json()["suggestions"]
    assert any("Order of Draw" in s for s in sugg)


def test_admin_knowledge_base_and_analytics(client, llm, monkeypatch):
    from classquiz.config import settings

    _run(client, _clear_ai_redis)
    _run(client, _delete_test_documents)
    monkeypatch.setattr(settings(), "admin_emails", AI_EMAIL)
    _login(client, AI_EMAIL)
    cfg = client.get("/api/v1/clash/ai/admin/config")
    assert cfg.status_code == 200
    body = cfg.json()
    assert {p["name"] for p in body["providers"]} >= {"opencode_go", "zenmux"}
    assert "test-go-key" not in cfg.text and "test-zen-key" not in cfg.text
    assert body["active_routes"][0] == {"provider": "opencode_go", "model": "deepseek-v4.1-flash"}
    assert (
        client.put("/api/v1/clash/ai/admin/config", json={"changes": {"opencode_go_api_key": "x"}}).status_code == 422
    )
    updated = client.put("/api/v1/clash/ai/admin/config", json={"changes": {"daily_user_limit": 42}}).json()
    assert updated["config"]["daily_user_limit"] == 42
    client.delete("/api/v1/clash/ai/admin/config")

    doc = client.post(
        "/api/v1/clash/ai/admin/knowledge",
        json={
            "title": "Capillary puncture guide",
            "source": "Program handout",
            "content": (
                "# Capillary puncture\n\n"
                "Wipe away the first drop of blood (zymurgy-marker) with gauze before filling."
            ),
        },
    ).json()
    assert doc["verification_status"] == "pending" and doc["chunks"] == 1
    conv = client.post("/api/v1/clash/ai/conversations", json={}).json()
    llm.handler = lambda p, n: llm.text("Wipe the first drop [S1].")
    client.post(
        f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "capillary puncture first drop"}
    )
    assert "zymurgy-marker" not in llm.all_prompt_text()  # pending documents are never retrieved

    client.patch(f"/api/v1/clash/ai/admin/knowledge/{doc['id']}", json={"verification_status": "approved"})
    client.post(
        f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "capillary puncture first drop again"}
    )
    assert "zymurgy-marker" in llm.all_prompt_text()

    analytics = client.get("/api/v1/clash/ai/admin/analytics?days=1").json()
    assert analytics["interactions"] >= 1 and "model_distribution" in analytics
    assert client.delete(f"/api/v1/clash/ai/admin/knowledge/{doc['id']}").status_code == 200


# -- voice ---------------------------------------------------------------------------------


def test_defaults_use_zenmux_for_chat_and_voice():
    from classquiz.config import Settings

    fields = Settings.model_fields
    assert fields["ai_default_provider"].default == "zenmux"
    assert fields["ai_default_model"].default == "deepseek/deepseek-v4.1-flash"
    assert fields["ai_secondary_model"].default == "z-ai/glm-5.3-flash"
    assert fields["ai_voice_provider"].default == "zenmux"
    assert fields["ai_tts_model"].default == "qwen/qwen-audio-3.1-tts-flash"


def test_speakable_text_strips_markdown_and_citations():
    from classquiz.ai_tutor.services.voice import speakable_text

    md = "## Order of draw\n\n**Blood cultures** go first [S1].\n\n- EDTA is late [S2, S3]\n- See [CLSI](https://x.y)"
    out = speakable_text(md, 2500)
    assert out == "Order of draw. Blood cultures go first. EDTA is late. See CLSI."
    assert len(speakable_text("Sentence one. " * 400, 200)) <= 200


def test_pcm_is_wrapped_as_wav():
    from classquiz.ai_tutor.services.voice import to_wav, wav_duration_seconds

    pcm = b"\x00\x01" * 24000  # one second of 16-bit mono at 24 kHz
    wav, mime = to_wav(pcm, "audio/L16;rate=24000")
    assert mime == "audio/wav" and wav[:4] == b"RIFF" and wav[8:12] == b"WAVE"
    assert abs(wav_duration_seconds(wav) - 1.0) < 0.01
    mp3, mime = to_wav(b"ID3...", "audio/mpeg")
    assert mime == "audio/mpeg" and mp3 == b"ID3..."


@pytest.mark.asyncio
async def test_zenmux_audio_endpoints():
    import base64

    seen: list[tuple[str, dict]] = []

    def handle(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        seen.append((request.url.path, body))
        if request.url.path.endswith("/audio/transcriptions"):
            return httpx.Response(200, json={"text": " what is the order of draw ", "usage": {"seconds": 2}})
        audio = base64.b64encode(b"\x00\x00" * 100).decode()
        return httpx.Response(200, json={"audio": audio, "mime_type": "audio/L16;rate=24000", "usage": {}})

    zen = ZenMuxProvider("zen-key", transport=httpx.MockTransport(handle))
    result = await zen.transcribe(model="qwen/qwen3-asr-flash", audio_b64="AAAA", audio_format="webm", language="en")
    assert result["text"] == "what is the order of draw"
    assert seen[-1][0] == "/api/v1/audio/transcriptions"
    assert seen[-1][1]["input_audio"] == {"data": "AAAA", "format": "webm"}
    audio, mime, _ = await zen.speech(model="qwen/qwen-audio-3.1-tts-flash", text="Hi", voice="Ava_v3.1")
    assert seen[-1][0] == "/api/v1/audio/speech" and seen[-1][1]["voice"] == "Ava_v3.1"
    assert len(audio) == 200 and mime.startswith("audio/L16")


def test_voice_api_transcribe_and_speak_owned_messages(client, llm, monkeypatch):
    import base64

    from classquiz.config import settings

    _run(client, _clear_ai_redis)
    monkeypatch.setattr(settings(), "ai_voice_provider", "zenmux")
    _login(client, AI_EMAIL)
    status = client.get("/api/v1/clash/ai/status").json()
    assert status["voice"]["enabled"] is True and status["voice"]["server"] is True
    assert status["voice"]["default_voice"] == "Cindy_v3.1" and "Brian_v3.1" in status["voice"]["voices"]

    def handler(payload, n):
        if payload["_path"].endswith("/audio/transcriptions"):
            return httpx.Response(200, json={"text": "Explain the order of draw", "usage": {}})
        if payload["_path"].endswith("/audio/speech"):
            audio = base64.b64encode(b"\x00\x00" * 2400).decode()
            return httpx.Response(200, json={"audio": audio, "mime_type": "audio/L16;rate=24000", "usage": {}})
        return llm.text("Blood cultures first [S1].")

    llm.handler = handler
    resp = client.post("/api/v1/clash/ai/voice/transcribe", json={"audio": base64.b64encode(b"x" * 64).decode()})
    assert resp.status_code == 200 and resp.json()["text"] == "Explain the order of draw"
    too_big = base64.b64encode(b"x" * (60 * 32_000 + 1)).decode()
    assert client.post("/api/v1/clash/ai/voice/transcribe", json={"audio": too_big}).status_code == 413

    conv = client.post("/api/v1/clash/ai/conversations", json={}).json()
    done = client.post(
        f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "order of draw", "stream": False}
    ).json()
    message_id = done["message"]["id"]
    audio = client.post("/api/v1/clash/ai/voice/speech", json={"message_id": message_id})
    assert audio.status_code == 200 and audio.headers["content-type"] == "audio/wav"
    assert audio.content[:4] == b"RIFF"
    spoken = next(r for r in reversed(llm.requests) if r["_path"].endswith("/audio/speech"))
    assert "[S1]" not in spoken["input"] and spoken["model"] == "qwen/qwen-audio-3.1-tts-flash"
    assert spoken["voice"] == "Cindy_v3.1"

    _login(client, AI_EMAIL_2)
    assert client.post("/api/v1/clash/ai/voice/speech", json={"message_id": message_id}).status_code == 404


def test_tts_falls_back_to_default_voice_when_voice_is_rejected(client, llm, monkeypatch):
    import base64

    from classquiz.config import settings

    _run(client, _clear_ai_redis)
    monkeypatch.setattr(settings(), "ai_voice_provider", "zenmux")
    _login(client, AI_EMAIL)

    def handler(payload, n):
        if payload["_path"].endswith("/audio/speech"):
            if payload.get("voice"):
                return httpx.Response(400, json={"error": {"message": "invalid voice"}})
            audio = base64.b64encode(b"\x00\x00" * 240).decode()
            return httpx.Response(200, json={"audio": audio, "mime_type": "audio/L16;rate=24000", "usage": {}})
        return llm.text("ok")

    llm.handler = handler
    resp = client.post("/api/v1/clash/ai/voice/speech", json={"text": "Blood cultures are drawn first."})
    assert resp.status_code == 200 and resp.content[:4] == b"RIFF"
    voices = [r.get("voice") for r in llm.requests if r["_path"].endswith("/audio/speech")][-2:]
    assert voices == ["Cindy_v3.1", None]


# -- external references (real NCBI responses saved as fixtures) -----------------------------

FIXTURES = __import__("pathlib").Path(__file__).parent / "fixtures"


def test_ncbi_bookshelf_parses_real_esummary():
    from classquiz.ai_tutor.tools.medical_search import _ncbi_bookinfo, parse_ncbi_summaries

    data = json.loads((FIXTURES / "ncbi_books_esummary.json").read_text())
    result = data["result"]
    info = _ncbi_bookinfo(result["5939520"]["bookinfo"])
    assert info == {
        "book": "WHO consolidated guidelines on tuberculosis: Module 3: Diagnosis",
        "chapter": "Recommendations for diagnosis of TB infection",
        "published": "Geneva: World Health Organization; 2026",
    }
    sources = parse_ncbi_summaries(result, ["5939520"], "tuberculin skin test TB infection", 3)
    assert len(sources) == 1
    src = sources[0]
    assert src.url == "https://www.ncbi.nlm.nih.gov/books/NBK626159/"
    assert src.title.startswith("3.2. Tuberculin skin tests")
    assert src.section == "WHO consolidated guidelines on tuberculosis: Module 3: Diagnosis"
    assert "World Health Organization; 2026" in src.snippet and "who387985" not in src.snippet
    # The real search for "phlebotomy" returned this TB section; the relevance filter drops it.
    assert parse_ncbi_summaries(result, ["5939520"], "phlebotomy", 3) == []


@pytest.mark.asyncio
async def test_ncbi_bookshelf_search_flow_with_real_responses(monkeypatch):
    from classquiz.ai_tutor.tools import medical_search
    from classquiz.config import settings

    async def no_cache(*_a, **_k):
        return None

    monkeypatch.setattr(medical_search, "cache_get", no_cache)
    monkeypatch.setattr(medical_search, "cache_set", no_cache)
    monkeypatch.setattr(settings(), "ai_external_contact_email", "admin@example.org")
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        name = "ncbi_books_esearch.json" if "esearch" in request.url.path else "ncbi_books_esummary.json"
        return httpx.Response(200, text=(FIXTURES / name).read_text())

    sources = await medical_search.search_ncbi_bookshelf("tuberculin skin test", transport=httpx.MockTransport(handle))
    assert [s.source_id for s in sources] == ["ncbi_bookshelf:NBK626159"]
    assert seen[0].url.params["db"] == "books" and seen[0].url.params["tool"] == "cma-clash"
    assert seen[0].url.params["email"] == "admin@example.org"
    assert seen[1].url.params["id"] == "5939520,5939502"


@pytest.mark.asyncio
async def test_medlineplus_parses_documented_xml(monkeypatch):
    from classquiz.ai_tutor.tools import medical_search

    async def no_cache(*_a, **_k):
        return None

    monkeypatch.setattr(medical_search, "cache_get", no_cache)
    monkeypatch.setattr(medical_search, "cache_set", no_cache)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?><nlmSearchResult><term>diabetes medicines</term><count>1</count>'
        '<list num="1" start="0" per="1"><document rank="0" url="https://medlineplus.gov/diabetesmedicines.html">'
        '<content name="title">&lt;span class="qt0"&gt;Diabetes&lt;/span&gt; Medicines</content>'
        '<content name="FullSummary">&lt;p&gt;Diabetes means your blood glucose is too high.&lt;/p&gt;</content>'
        "</document></list></nlmSearchResult>"
    )
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text=xml, headers={"content-type": "text/xml"})

    sources = await medical_search.search_medlineplus("diabetes medicines", transport=httpx.MockTransport(handle))
    assert seen[0].url.host == "wsearch.nlm.nih.gov" and seen[0].url.params["db"] == "healthTopics"
    assert sources[0].title == "Diabetes Medicines"
    assert sources[0].snippet == "Diabetes means your blood glucose is too high."
    assert sources[0].url == "https://medlineplus.gov/diabetesmedicines.html"


# -- streaming speech and voice-aware replies -------------------------------------------------


def _speech_sse(chunks: list[bytes], usage: dict | None = None) -> str:
    import base64

    events = [
        {"type": "speech.audio.delta", "audio": base64.b64encode(c).decode(), "mime_type": "audio/L16;rate=24000"}
        for c in chunks
    ]
    events.append({"type": "speech.audio.done", "usage": usage or {"input_tokens": 5, "output_tokens": 50}})
    return "".join(f"data: {json.dumps(e)}\n\n" for e in events) + "data: [DONE]\n\n"


def test_default_voice_is_american():
    from classquiz.config import Settings

    assert Settings.model_fields["ai_tts_voice"].default == "Cindy_v3.1"


def test_speak_streams_pcm_as_it_is_synthesized(client, llm, monkeypatch):
    from classquiz.config import settings

    _run(client, _clear_ai_redis)
    monkeypatch.setattr(settings(), "ai_voice_provider", "zenmux")
    _login(client, AI_EMAIL)

    def handler(payload, n):
        if payload["_path"].endswith("/audio/speech"):
            assert payload["stream"] is True
            # odd-sized chunks: the endpoint must keep 16-bit samples aligned
            return httpx.Response(
                200,
                text=_speech_sse([b"\x01\x02\x03", b"\x04\x05\x06"]),
                headers={"content-type": "text/event-stream"},
            )
        return llm.text("ok")

    llm.handler = handler
    resp = client.post("/api/v1/clash/ai/voice/speak", json={"text": "**Blood cultures** go first [S1]."})
    assert resp.status_code == 200
    assert resp.headers["x-audio-format"] == "pcm_s16le" and resp.headers["x-sample-rate"] == "24000"
    assert resp.content == b"\x01\x02\x03\x04\x05\x06"
    spoken = next(r for r in reversed(llm.requests) if r["_path"].endswith("/audio/speech"))
    assert spoken["input"] == "Blood cultures go first." and spoken["voice"] == "Cindy_v3.1"

    # A student's chosen voice is used when it is one we offer; anything else gets the default.
    assert (
        client.post("/api/v1/clash/ai/voice/speak", json={"text": "Hi there.", "voice": "Brian_v3.1"}).status_code
        == 200
    )
    spoken = next(r for r in reversed(llm.requests) if r["_path"].endswith("/audio/speech"))
    assert spoken["voice"] == "Brian_v3.1"
    assert (
        client.post("/api/v1/clash/ai/voice/speak", json={"text": "Hi there.", "voice": "Luca_v3.1"}).status_code == 200
    )
    spoken = next(r for r in reversed(llm.requests) if r["_path"].endswith("/audio/speech"))
    assert spoken["voice"] == "Cindy_v3.1"


def test_speak_falls_back_to_default_voice_and_enforces_budget(client, llm, monkeypatch):
    from classquiz.ai_tutor import config as ai_config
    from classquiz.config import settings

    _run(client, _clear_ai_redis)
    monkeypatch.setattr(settings(), "ai_voice_provider", "zenmux")
    _login(client, AI_EMAIL)

    def handler(payload, n):
        if payload["_path"].endswith("/audio/speech"):
            if payload.get("voice"):
                return httpx.Response(400, json={"error": {"message": "invalid voice"}})
            return httpx.Response(200, text=_speech_sse([b"\x00\x00"]), headers={"content-type": "text/event-stream"})
        return llm.text("ok")

    llm.handler = handler
    ok = client.post("/api/v1/clash/ai/voice/speak", json={"text": "Hello there."})
    assert ok.status_code == 200 and ok.content == b"\x00\x00"
    monkeypatch.setattr(settings(), "ai_tts_daily_chars", 20)
    ai_config._cache = None
    over = client.post("/api/v1/clash/ai/voice/speak", json={"text": "This sentence is longer than the budget."})
    assert over.status_code == 429 and over.json()["detail"]["code"] == "ai_voice_limit"


def test_voice_flag_shapes_the_prompt_and_capabilities_are_always_described(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    conv = client.post("/api/v1/clash/ai/conversations", json={}).json()
    llm.handler = lambda p, n: llm.text("Blood cultures come first.")
    client.post(
        f"/api/v1/clash/ai/conversations/{conv['id']}/messages",
        json={"content": "what goes first", "stream": False, "voice": True},
    )
    voice_prompt = llm.all_prompt_text()
    assert "your reply is spoken aloud" in voice_prompt
    assert "Never say you cannot speak, read aloud" in voice_prompt
    assert llm.requests[-1]["max_tokens"] <= 900
    client.post(f"/api/v1/clash/ai/conversations/{conv['id']}/messages", json={"content": "and then?", "stream": False})
    typed_prompt = llm.all_prompt_text()
    assert "your reply is spoken aloud" not in typed_prompt
    assert "Never say you cannot speak, read aloud" in typed_prompt


def test_spoken_turns_may_repeat_but_typed_duplicates_are_rejected(client, llm):
    _run(client, _clear_ai_redis)
    _login(client, AI_EMAIL)
    conv = client.post("/api/v1/clash/ai/conversations", json={}).json()
    llm.handler = lambda p, n: llm.text("Blood cultures come first.")
    url = f"/api/v1/clash/ai/conversations/{conv['id']}/messages"
    for _ in range(2):
        spoken = client.post(url, json={"content": "say that again", "stream": False, "voice": True})
        assert spoken.status_code == 200
    assert client.post(url, json={"content": "what goes first", "stream": False}).status_code == 200
    typed_again = client.post(url, json={"content": "what goes first", "stream": False})
    assert typed_again.status_code == 409
