<!--
SPDX-FileCopyrightText: 2026 CMA Clash contributors

SPDX-License-Identifier: MPL-2.0
-->

# AI Tutor

The AI tutor adds conversational study help to CMA Clash: explanations of quiz questions and wrong answers,
topic tutoring, private AI practice sets, and study recommendations from existing topic statistics.
It is a module of the FastAPI backend (`classquiz/ai_tutor/`) and the SvelteKit frontend
(`frontend/src/lib/ai-tutor/`, `frontend/src/lib/components/ai-tutor/`, `/tutor`). It is **off by default** and the
rest of the platform behaves exactly as before when it is disabled or a provider is down.

## Enabling it (ZenMux)

ZenMux is the default provider for chat, voice input and voice output, so one key is enough.

1. Create an API key in the ZenMux console (pay-as-you-go balance or a ZenMux subscription).
2. Set these on the backend (Render dashboard, `docker-compose.yml`, or `.env`). Keys stay server-side.

   ```env
   AI_TUTOR_ENABLED=true
   ZENMUX_API_KEY=...
   ```

   Everything else has working defaults:

   | Purpose | Model (ZenMux slug) |
   |---|---|
   | Chat (primary) | `deepseek/deepseek-v4.1-flash` |
   | Chat (fallback) | `z-ai/glm-5.3-flash` |
   | Speech-to-text | `qwen/qwen3-asr-flash` |
   | Text-to-speech | `qwen/qwen-audio-3.1-tts-flash` (default American voice `Cindy_v3.1`, set with `AI_TTS_VOICE`; students can pick any of the 11 American voices in voice mode) |

3. Run `alembic upgrade head` (revision `d4e5f6a7b8c9`) and restart. The backend logs any configuration problem at
   startup; `GET /api/v1/clash/ai/status` should report `"available": true`.
4. As a site admin, `GET /api/v1/clash/ai/admin/models?provider=zenmux` lists ZenMux's live catalog if you want to
   switch models (`AI_DEFAULT_MODEL`, `AI_SECONDARY_MODEL`, `AI_STT_MODEL`, `AI_TTS_MODEL`).

### Adding OpenCode Go later

Add the key and make it primary; ZenMux stays as the fallback and keeps handling voice:

```env
OPENCODE_GO_API_KEY=...
AI_DEFAULT_PROVIDER=opencode_go
AI_DEFAULT_MODEL=deepseek-v4.1-flash
```

### Providers

All providers use the OpenAI Chat Completions wire format over `httpx`; there is no vendor SDK.

| Provider name | Key variable | Default base URL | Notes |
|---|---|---|---|
| `opencode_go` | `OPENCODE_GO_API_KEY` | `https://opencode.ai/inference/go/openai/v1` (`OPENCODE_GO_BASE_URL`) | OpenCode Go subscription. Sends a stable `x-opencode-session` header per conversation (better routing and prompt caching) and a `cma-clash-tutor/1.0` user agent. Cost is recorded as $0 per token because the plan is flat-rate; the plan's rolling/weekly/monthly meters are shown at `GET /admin/provider-usage`. Some models (e.g. DeepSeek) require the workspace's Global region to be enabled in the OpenCode console. |
| `zenmux` | `ZENMUX_API_KEY` | `https://zenmux.ai/api/v1` (`ZENMUX_BASE_URL`) | Model ids are ZenMux slugs such as `deepseek/...` or `z-ai/...`. Per-token prices for cost estimates go in `AI_MODEL_PRICES`. |
| `openrouter` | `OPENROUTER_API_KEY` | `https://openrouter.ai/api/v1` | |
| `custom` | `AI_API_KEY` | `AI_BASE_URL` | Any OpenAI-compatible endpoint. |

Routing is deliberately simple: one inexpensive default model for everything, the secondary route only when the
primary fails before any text has been streamed, and `AI_MULTIMODAL_PROVIDER/MODEL` reserved for image input.
Requests that fail on a transient error (timeout, 429, 5xx) are retried with backoff before failing over. If a gateway
rejects structured-output (`json_schema`), the client degrades to `json_object` and then to prompt-only JSON, and the
result is always validated with Pydantic.

### All settings

| Variable | Default | Purpose |
|---|---|---|
| `AI_TUTOR_ENABLED` | `false` | Master switch (admins can also toggle at runtime). |
| `AI_DEFAULT_PROVIDER` / `AI_DEFAULT_MODEL` | `zenmux` / `deepseek/deepseek-v4.1-flash` | Primary route. |
| `AI_SECONDARY_PROVIDER` / `AI_SECONDARY_MODEL` | `zenmux` / `z-ai/glm-5.3-flash` | Failover route. |
| `AI_MULTIMODAL_PROVIDER` / `AI_MULTIMODAL_MODEL` | unset | Image-capable route. |
| `AI_TEMPERATURE` | `0.4` | |
| `AI_MAX_OUTPUT_TOKENS` | `4096` | Hints during live questions are capped at 600. |
| `AI_STREAMING_ENABLED` | `true` | SSE streaming; otherwise JSON responses. |
| `AI_MAX_TOOL_ITERATIONS` | `5` | Tool-call rounds per message (0 disables tools). |
| `AI_REQUEST_TIMEOUT_SEC` / `AI_MAX_RETRIES` | `60` / `2` | |
| `AI_DAILY_USER_LIMIT` | `100` | Messages + regenerations + practice generations per user per day. |
| `AI_PER_MINUTE_USER_LIMIT` | `12` | Burst limit. |
| `AI_MAX_CONCURRENT_REQUESTS` | `3` | Concurrent generations per user. |
| `AI_DAILY_USER_SPEND_LIMIT_USD` | `0` (off) | Uses `AI_MODEL_PRICES` estimates. |
| `AI_MODEL_PRICES` | built-in list prices for the default ZenMux models | JSON `{"model-id": [input_usd_per_1M, output_usd_per_1M]}` overrides. |
| `AI_VOICE_ENABLED` / `AI_VOICE_PROVIDER` | `true` / `zenmux` | Server voice. Without a configured provider the browser's built-in speech is used where available. |
| `AI_STT_MODEL` / `AI_TTS_MODEL` / `AI_TTS_VOICE` | see above | Other American voices: `Abby_v3.1`, `Annie_v3.1`, `Beth_v3.1`, `Cindy_v3.1` (female), `Andy_v3.1`, `Brian_v3.1`, `David_v3.1` (male). `Emily`, `Luna`, `Eric` and `Luca` are British. |
| `AI_VOICE_MAX_SECONDS` / `AI_TTS_MAX_CHARS` / `AI_VOICE_DAILY_USER_LIMIT` | `60` / `2500` / `300` | Recording length, length of one read-aloud answer, transcriptions per user per day. |
| `AI_TTS_DAILY_CHARS` | `60000` | Characters spoken per user per day (about an hour of speech). |
| `AI_RETRIEVAL_ENABLED` | `true` | Internal retrieval (question bank, study guides, approved documents). |
| `AI_EXTERNAL_SEARCH_ENABLED` | `true` | MedlinePlus / NCBI Bookshelf, used only when internal content is insufficient. |
| `AI_EXTERNAL_CONTACT_EMAIL` | unset | Sent with MedlinePlus/NCBI requests (with `tool=cma-clash`) so NLM can contact you about problems. Recommended. |
| `AI_MCP_ENABLED` / `AI_MCP_SERVERS` | `false` / `[]` | Optional MCP tools (below). |
| `AI_PRACTICE_XP_ENABLED` | `false` | XP for completed AI practice sets (see Gamification). |
| `AI_PRACTICE_XP_PER_SESSION` / `AI_PRACTICE_XP_DAILY_SESSIONS` | `20` / `3` | |

Admins can override the non-secret values at runtime (`PUT /api/v1/clash/ai/admin/config`); overrides are stored in
Redis under `ai_tutor:config`. Credentials and endpoints can only be set in the environment.

## How a message is answered

1. **Context** (`services/context_builder.py`). The browser sends only references: a quiz id and question index, a
   live game PIN, a topic slug, a practice id. The server loads and authorizes the content (private quizzes are only
   visible to their owner) and adds certification and topic information. The context is rebuilt on every message.
2. **Retrieval** (`retrieval/`). The question's own CMA Clash explanation and references come first, then the
   question bank (a per-question Meilisearch index, `<MEILISEARCH_INDEX>_tutor_questions`, with an in-process
   Postgres fallback), topic study guides, and admin-approved knowledge documents. Only if that is insufficient are
   MedlinePlus and NCBI Bookshelf queried. Results are cached in Redis (1 h internal, 7 days external).
3. **Model** (`services/orchestrator.py`). System prompt (`prompts/*.md`), tutoring mode, the selected explanation
   action, the context, an optional compact learning profile, a conversation summary, recent turns and the numbered
   sources. The model can call allowlisted server-side tools (`tools/registry.py`).
4. **Validation** (`services/response_validator.py`). Citation markers that don't match a retrieved source are removed;
   citations are stored from the retrieved records, never from model-written URLs (links in the answer text are shown
   as plain text). During live questions the full answer is checked for the withheld answer before anything is sent.
5. **Persistence and usage**: messages, citations, token counts, latency and estimated cost (`ai_usage`).

Streaming uses Server-Sent Events over `POST` (not Socket.IO), with events `user_message`, `status`, `delta`,
`replace`, `citations`, `done`, `error`. "Stop" calls `/cancel`; the partial answer is saved as `cancelled`.

## Voice

Students can talk to the tutor three ways:

* **Talk** (the "Talk" button in the message box, or "Start a voice conversation" on an empty chat): a hands-free
  conversation. The tutor listens, notices the pause at the end of the question, and starts speaking after the first
  sentence of its answer is written, while the rest is still being generated. When it finishes it listens again.
  Students can **talk over it to interrupt**: it stops speaking and generating straight away and takes the new
  question. Live captions show what was heard and what the tutor is saying. Mute pauses listening; End or Esc
  leaves. Headphones work best, since speakers can make the tutor hear itself.
* **Dictate** (mic button): speech is transcribed into the message box to edit before sending.
* **Read aloud** (speaker icon under an answer): plays the answer, starting as soon as the first sentence is ready.

Spoken turns are sent with `voice: true`, which adds `prompts/voice.md` to the system prompt: short, conversational
answers with no Markdown, still cited, ending with a follow-up question. Every prompt (`prompts/system.md`) tells the
model what the app can do (speak its replies, hear the student, which sources and tools it has), so it never claims it
cannot read aloud. Answers cite their sources inline, and a Sources list is shown under every answer.

How the audio flows:

* The browser splits the streaming answer into sentences (`SentenceChunker` in `frontend/src/lib/ai-tutor/voice.ts`).
  The first chunk goes as soon as one sentence is complete; later chunks are longer, unless playback is about to run
  dry, in which case the next complete sentence goes at once.
* Each chunk is sent to `POST /voice/speak` (plain text, at most 1200 characters). The backend strips Markdown and
  citation markers and streams ZenMux's speech output back as raw PCM (`application/octet-stream`, 16-bit mono;
  headers `X-Audio-Format: pcm_s16le` and `X-Sample-Rate`). The browser schedules the samples gap-free with Web Audio,
  so audio starts playing before a chunk has finished synthesizing.
* `POST /voice/transcribe` turns a recorded turn (base64 audio, at most `AI_VOICE_MAX_SECONDS`) into text.
  `POST /voice/speech` (an assistant message id, WAV response) is kept for older clients.
* End-of-speech detection and talk-to-interrupt use the open microphone's level against an adaptive noise floor,
  checked on a timer so they keep working in a background tab.

If the provider rejects `AI_TTS_VOICE`, the request is retried once with the model's default voice. Voice requests
use the same per-minute limit as chat plus their own daily caps (`AI_VOICE_DAILY_USER_LIMIT` transcriptions,
`AI_TTS_DAILY_CHARS` spoken characters), and are recorded in `ai_usage` as `stt` / `tts`. Spoken turns skip the
duplicate-message check, so "say that again" works twice in a row. If server voice is unavailable, the browser's Web
Speech APIs are used (an American English voice is picked when there is one); talk-to-interrupt then needs a tap.

## Competitive integrity

* While a live game or battle question is open, the tutor gets the question and choices **without** the answer key,
  explanation or references, runs without tools, may give only a brief conceptual hint, and its output is buffered and
  checked for the withheld answer. Questions that haven't been shown yet are refused (`409 assessment_active`).
* After the question closes, the same conversation automatically gets the full explanation.
* Admins can turn live hints off entirely (`live_hints_enabled=false`).
* AI traffic never touches Socket.IO game events, and AI-generated questions never enter shared quizzes or live games.

## Personalization and gamification

* Weak topics come from the existing `UserTopicStat` (lifetime) plus per-answer `XpEvent` rows (recent accuracy) and
  submitted AI practice sets. A Wilson score interval with a minimum of 8 answers decides `weak` / `developing` /
  `strong`, so a single wrong answer never marks a topic weak. Recommendations link to `/study/<topic>` and the topic's
  public quiz. Students can turn personalization off in their preferences.
* Chatting never awards XP. AI practice XP is **off by default**: XP updates leaderboards through the existing
  `award_xp` service, so turn it on only if self-generated practice should count. When enabled it requires at least 5
  questions and 60% correct, is awarded once per set, and is capped per day.

## AI practice questions

`POST /practice/generate` grounds generation in the topic's study guides, question bank and approved documents.
Each draft must pass strict Pydantic schemas and structural checks (one correct answer that matches a choice, distinct
choices, no "all/none of the above", an explanation for every distractor, references only to retrieved sources;
high-risk items such as dosing or CPR numbers must cite a source). A second, independent model pass answers each
question without the key; disagreement, ambiguity or lack of source support rejects the item. Sets are private
(`ai_generated_practice`), answers stay hidden until submission, and grading happens on the server.

## Medical safety

The prompts restrict the tutor to exam education: no diagnosis or individualized treatment, emergencies go to 911 or
the local emergency number, pharmacology only as exam content. Messages that describe personal urgent symptoms get a
fixed safety notice before the answer. When the model finds a conflict between the official answer/explanation and a
source it calls `flag_discrepancy`; students can also report "Conflicts with the answer key". Both appear in the admin
review queue.

## MCP tools (optional)

```env
AI_MCP_ENABLED=true
AI_MCP_SERVERS=[{"name":"terms","url":"https://mcp.example.org/mcp","headers":{"Authorization":"Bearer ..."},"allowed_tools":["define_term"]}]
```

Streamable-HTTP MCP servers only; HTTPS required (localhost allowed for development). Only tools named in
`allowed_tools` are exposed. Calls run server-side with argument checks, timeouts, output limits and audit logging
(`classquiz.ai_tutor.audit` logger). Results are labelled as untrusted data. If a server is unreachable the tutor
continues without it.

## API (`/api/v1/clash/ai`)

| Method | Path | |
|---|---|---|
| GET | `/status`, `/suggestions` | Availability, modes, actions; contextual starter prompts |
| POST/GET | `/conversations` | Create (with context) / list |
| GET/PATCH/DELETE | `/conversations/{id}` | Read with messages and citations / rename or change mode / delete |
| POST | `/conversations/{id}/messages` | Send (`content` and/or `action`, `mode`, `stream`) |
| POST | `/conversations/{id}/regenerate`, `/cancel`, `/feedback` | |
| POST | `/practice/generate`, `/practice/{id}/submit` | |
| GET | `/practice`, `/practice/{id}` | |
| GET | `/learning-profile`, `/recommendations`, `/usage` | |
| GET/PUT | `/preferences` | Mode, explanation level, personalization |
| POST | `/voice/transcribe`, `/voice/speak`, `/voice/speech` | Speech to text; streaming speech for text; WAV for a stored answer |
| — | `/admin/*` | Site admins: `config`, `models`, `provider-usage`, `analytics`, `errors`, `feedback`, `discrepancies`, `knowledge`, `reindex` |

All endpoints use the existing session/JWT authentication; every user-owned record is filtered by the authenticated
user. Knowledge documents are added as pending and are only retrievable after an admin approves them.

## Data

Tables (migration `d4e5f6a7b8c9`): `ai_conversations`, `ai_messages`, `ai_message_citations`, `ai_message_feedback`,
`ai_student_preferences`, `ai_generated_practice`, `ai_usage`, `ai_discrepancy_flags`, `knowledge_documents`,
`knowledge_chunks`. Deleting a user removes their tutor data; their usage rows are kept anonymized for cost reporting.

## Deployment notes

* With Caddy (Docker), `/api` goes straight to FastAPI and streaming works as-is. If you put another proxy in front,
  disable response buffering for `/api/v1/clash/ai/` (the backend already sends `X-Accel-Buffering: no`).
* When the SvelteKit server proxies `/api` (Vercel split), tutor `POST`s are proxied without the normal 25 s timeout
  and without retries. Hosting limits on function duration still apply to long streams.

## Tests

`classquiz/tests/test_ai_tutor.py` runs the providers and the full API against an in-process OpenAI-compatible mock:
streaming, tool calls, OpenCode Go headers and endpoints, ZenMux failover, citation validation, live-question
protection, ownership, rate limits, practice validation, knowledge approval and admin access.
`frontend/src/lib/ai-tutor/api.test.ts` covers the SSE parser.

## Not done yet

* The default ZenMux model slugs come from ZenMux's published model pages and API docs; they were not exercised with a real key.
* The live Meilisearch question index path is implemented but was only exercised through its database fallback.
* Embedding/vector retrieval: `knowledge_chunks.embedding` exists, retrieval is lexical with medical synonym expansion.
* Image upload for multimodal questions: routing exists, there is no upload UI yet.
* Admin features are API-only; there is no admin screen for them yet.
* Spoken answers start after the full text answer is ready (no sentence-by-sentence streaming of audio yet).
* The 100–200 question medical evaluation benchmark (spec §18.3) still needs to be written and run per candidate model.
