from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ROOT_DIR = _BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(_ROOT_DIR / ".env", _BACKEND_DIR / ".env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "dev"
    app_secret_key: str = "change-me"
    app_base_url: str = "http://localhost:3000"
    api_base_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"

    database_url: str = "postgresql+psycopg://atmind:atmind@localhost:5432/at_mind"

    supabase_url: str = ""
    supabase_service_role_key: str = ""
    storage_bucket_manuals: str = "manuals"
    storage_bucket_submissions: str = "submissions"
    storage_bucket_sources: str = "sources"

    jwt_secret: str = "change-me"
    jwt_expire_minutes: int = 1440

    # "" = auto: personal/env Gemini key → gemini, else relay_url → relay, else friendly error.
    ai_provider: str = ""
    ai_model_primary: str = ""
    ai_model_fallback: str = ""
    gemini_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    ai_temperature: float = 0.1
    ai_max_output_tokens: int = 4096
    ai_request_timeout_seconds: int = 120

    # Owner-hosted relay (holds the Gemini key server-side and enforces daily limits).
    # Baked default = the Render service from render.yaml; override with RELAY_URL (env/.env).
    relay_url: str = "https://at-mind-relay.onrender.com"
    relay_timeout_seconds: int = 180

    max_upload_mb: int = 25
    max_pages: int = 60
    pdf_dpi: int = 200

    redis_url: str = "redis://localhost:6379/0"
    queue_name: str = "at_mind_evals"

    sentry_dsn: str = ""
    log_level: str = "INFO"


settings = Settings()
