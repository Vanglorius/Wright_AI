"""Application configuration using Pydantic BaseSettings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """FareGenie application settings loaded from environment variables."""

    # Application
    app_name: str = "FareGenie"
    app_env: str = "development"
    debug: bool = False
    secret_key: str = "change-me-in-production"
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str = "postgresql+asyncpg://faregenie:faregenie@localhost:5432/faregenie"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Anthropic (Claude API)
    anthropic_api_key: str = ""
    claude_model: str = "claude-sonnet-4-20250514"

    # Amadeus Flight API
    amadeus_client_id: str = ""
    amadeus_client_secret: str = ""
    amadeus_env: str = "test"

    # Exchange Rate API
    fx_api_key: str = ""
    fx_api_url: str = "https://v6.exchangerate-api.com/v6"

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_id_pro: str = ""
    stripe_price_id_premium: str = ""

    # JWT Authentication
    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "noreply@faregenie.com"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Rate Limiting (requests per hour)
    rate_limit_free: int = 5
    rate_limit_pro: int = 20
    rate_limit_premium: int = 50

    # Cache TTLs (seconds)
    cache_ttl_analysis: int = 14400  # 4 hours
    cache_ttl_fare: int = 1800  # 30 minutes
    cache_ttl_fx: int = 3600  # 1 hour
    cache_ttl_airports: int = 86400  # 24 hours

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "case_sensitive": False}


settings = Settings()
