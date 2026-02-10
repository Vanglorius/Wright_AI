"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "CreatorPulse"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-me-in-production"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/creatorpulse"
    database_url_sync: str = "postgresql://postgres:postgres@localhost:5432/creatorpulse"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/auth/google/callback"

    # Claude API
    anthropic_api_key: str = ""
    claude_model: str = "claude-sonnet-4-5-20250514"

    # Stripe
    stripe_secret_key: str = ""
    stripe_publishable_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_creator: str = ""  # price ID for $9.99/mo
    stripe_price_pro: str = ""  # price ID for $24.99/mo
    stripe_price_agency: str = ""  # price ID for $79.99/mo
    stripe_price_single: str = ""  # price ID for $4.99 one-time

    # Encryption key for OAuth tokens
    token_encryption_key: str = "change-me-in-production-32bytes!"

    # Rate limits
    free_analyses_per_month: int = 1
    creator_analyses_per_month: int = 4
    pro_analyses_per_month: int = 100  # "unlimited" but capped for safety

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
