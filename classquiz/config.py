# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0

import re
from functools import lru_cache

from redis import asyncio as redis_lib
import redis as redis_base_lib
from pydantic import RedisDsn, PostgresDsn, BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
import meilisearch as MeiliSearch
from arq import create_pool
from arq.connections import RedisSettings, ArqRedis
import logging

from classquiz.storage import Storage

LOGGER = logging.getLogger(f"uvicorn.{__name__}")

# Origins of the local dev servers (SvelteKit `vite dev`, default port 3000).
LOCAL_DEV_ORIGINS: tuple[str, ...] = (
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
)


class CustomOpenIDProvider(BaseModel):
    scopes: str | None = "openid email profile"
    server_metadata_url: str
    client_id: str
    client_secret: str


class Settings(BaseSettings):
    """
    Settings class for the shop app.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_nested_delimiter="__",
        env_file_encoding="utf-8",
    )
    # Public site origin (emails, OAuth, QR). Production example: https://cmaclash.com
    root_address: str = "http://127.0.0.1:8000"
    redis: RedisDsn = "redis://localhost:6379/0?decode_responses=True"
    skip_email_verification: bool = False
    db_url: PostgresDsn | str = "postgresql://postgres:mysecretpassword@localhost:5432/classquiz"
    hcaptcha_key: str | None = None
    recaptcha_key: str | None = None
    mail_address: str | None = None
    mail_password: str | None = None
    mail_username: str | None = None
    mail_server: str | None = None
    mail_port: int = 587
    mail_from: str | None = None
    resend_api_key: str | None = None
    secret_key: str
    access_token_expire_minutes: int = 30
    cache_expiry: int = 86400
    sentry_dsn: str | None = None
    meilisearch_url: str = "http://127.0.0.1:7700"
    meilisearch_api_key: str | None = None
    meilisearch_index: str = "cmaclash"
    app_name: str = "CMA Clash"
    auto_seed_content: bool = False
    google_client_id: str | None = None
    google_client_secret: str | None = None
    github_client_id: str | None = None
    github_client_secret: str | None = None
    custom_openid_provider: CustomOpenIDProvider | None = None
    telemetry_enabled: bool = True
    free_storage_limit: int = 1074000000
    pixabay_api_key: str | None = None
    mods: list[str] = []
    registration_disabled: bool = False
    # Comma-separated browser origins for credentialed API access.
    # Production example: https://cmaclash.com,https://cmaclash.vercel.app
    # Comma-separated site admin emails (case-insensitive). Empty = first registered user only.
    admin_emails: str = ""
    cors_origins: str = ""
    # Also allow the local dev servers (vite on :3000, :5173) to call the API
    # directly. Off by default: a local origin can read credentialed responses.
    cors_allow_localhost: bool = False
    # Set when the SPA and API are on different sites without a reverse proxy (cookies need SameSite=None).
    cookie_cross_site: bool = False
    # Force Secure cookies (HTTPS). Enabled automatically when cookie_cross_site is true.
    cookie_secure: bool = False

    def parsed_cors_origins(self) -> list[str]:
        origins = [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
        if self.cors_allow_localhost:
            origins.extend(origin for origin in LOCAL_DEV_ORIGINS if origin not in origins)
        return origins

    def parsed_admin_emails(self) -> set[str]:
        if not self.admin_emails.strip():
            return set()
        return {email.strip().lower() for email in self.admin_emails.split(",") if email.strip()}

    # --- AI tutor (classquiz.ai_tutor). Off unless AI_TUTOR_ENABLED=true and a provider key is set. ---
    ai_tutor_enabled: bool = False
    # Provider names: zenmux, opencode_go, openrouter, custom (AI_BASE_URL + AI_API_KEY).
    # Defaults use ZenMux for both routes (one key). To add OpenCode Go later, set
    # AI_DEFAULT_PROVIDER=opencode_go, AI_DEFAULT_MODEL=deepseek-v4.1-flash and keep ZenMux as secondary.
    ai_default_provider: str = "zenmux"
    ai_default_model: str = "deepseek/deepseek-v4.1-flash"
    ai_secondary_provider: str | None = "zenmux"
    ai_secondary_model: str | None = "z-ai/glm-5.3-flash"
    ai_multimodal_provider: str | None = None
    ai_multimodal_model: str | None = None
    # Generic OpenAI-compatible endpoint used by the "custom" provider.
    ai_api_key: str | None = None
    ai_base_url: str | None = None
    # OpenCode Go subscription (https://opencode.ai/docs/console/go).
    opencode_go_api_key: str | None = None
    opencode_go_base_url: str = "https://opencode.ai/inference/go/openai/v1"
    # ZenMux gateway (https://zenmux.ai/docs).
    zenmux_api_key: str | None = None
    zenmux_base_url: str = "https://zenmux.ai/api/v1"
    openrouter_api_key: str | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    ai_temperature: float = 0.4
    ai_max_output_tokens: int = 4096
    ai_streaming_enabled: bool = True
    ai_max_tool_iterations: int = 5
    ai_request_timeout_sec: float = 60.0
    ai_max_retries: int = 2
    ai_daily_user_limit: int = 100
    ai_max_concurrent_requests: int = 3
    ai_per_minute_user_limit: int = 12
    ai_retrieval_enabled: bool = True
    ai_external_search_enabled: bool = True
    # Contact address sent to MedlinePlus and NCBI so NLM can reach you about problems (optional, recommended).
    ai_external_contact_email: str | None = None
    ai_mcp_enabled: bool = False
    # JSON list: [{"name": "...", "url": "https://.../mcp", "headers": {...}, "allowed_tools": ["..."]}]
    ai_mcp_servers: str = "[]"
    # JSON map of model -> [input_usd_per_1m, output_usd_per_1m] for cost estimates.
    ai_model_prices: str = "{}"
    # Optional per-user daily spend cap in USD (0 = off). Subscription providers report 0 marginal cost.
    ai_daily_user_spend_limit_usd: float = 0.0
    # Voice (speech-to-text and text-to-speech). Uses the provider's OpenAI-compatible
    # /audio/transcriptions and /audio/speech endpoints; the browser's built-in speech APIs are the fallback.
    ai_voice_enabled: bool = True
    ai_voice_provider: str = "zenmux"
    ai_stt_model: str = "qwen/qwen3-asr-flash"
    ai_tts_model: str = "qwen/qwen-audio-3.1-tts-flash"
    # Default Qwen-Audio system voice (case-sensitive). Students can pick another American voice in voice
    # mode; see TTS_VOICES in classquiz/ai_tutor/config.py. If ZenMux rejects it, the model's default is used.
    ai_tts_voice: str = "Cindy_v3.1"
    ai_voice_max_seconds: int = 60
    ai_tts_max_chars: int = 2500
    ai_voice_daily_user_limit: int = 300  # speech-to-text requests per user per day
    ai_tts_daily_chars: int = 60_000  # spoken characters per user per day (about an hour of speech)
    # XP for completed AI practice sessions (off by default so AI practice cannot move leaderboards).
    ai_practice_xp_enabled: bool = False
    ai_practice_xp_per_session: int = 20
    ai_practice_xp_daily_sessions: int = 3

    # storage_backend
    storage_backend: str  # either "local" or "s3"

    # if storage_backend == "local":
    storage_path: str | None = None

    # if storage_backend == "s3":
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_bucket_name: str = "classquiz"
    s3_base_url: str | None = None


async def initialize_arq():
    # skipcq: PYL-W0603
    global arq
    arq = await create_pool(RedisSettings.from_dsn(settings.redis))


@lru_cache()
def settings() -> Settings:
    return Settings()


pool = redis_lib.ConnectionPool().from_url(str(settings().redis))

redis: redis_base_lib.client.Redis = redis_lib.Redis(connection_pool=pool)
arq: ArqRedis = ArqRedis(pool_or_conn=pool)
storage: Storage = Storage(
    backend=settings().storage_backend,
    storage_path=settings().storage_path,
    access_key=settings().s3_access_key,
    secret_key=settings().s3_secret_key,
    bucket_name=settings().s3_bucket_name,
    base_url=settings().s3_base_url,
)

_meili_settings = settings()
meilisearch = MeiliSearch.Client(_meili_settings.meilisearch_url, _meili_settings.meilisearch_api_key)

ALLOWED_TAGS_FOR_QUIZ = ["b", "strong", "i", "em", "small", "mark", "del", "sub", "sup"]

ALLOWED_MIME_TYPES = ["image/png", "video/mp4", "image/jpeg", "image/gif", "image/webp"]

server_regex = rf"^{re.escape(settings().root_address)}/api/v1/storage/download/.{{36}}--.{{36}}$"
