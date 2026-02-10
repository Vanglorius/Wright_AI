from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AI Finance Coach"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_PREFIX: str = "/api"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://localhost:5432/ai_finance_coach"
    DATABASE_SYNC_URL: str = "postgresql://localhost:5432/ai_finance_coach"

    # Authentication
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # Anthropic Claude API
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-sonnet-4-20250514"
    CLAUDE_MAX_TOKENS: int = 4096

    # Stripe
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    STRIPE_PRICE_PREMIUM_MONTHLY: str = ""
    STRIPE_PRICE_PREMIUM_YEARLY: str = ""
    STRIPE_PRICE_PRO_MONTHLY: str = ""
    STRIPE_PRICE_PRO_YEARLY: str = ""

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Encryption
    ENCRYPTION_KEY: str = "change-me-32-byte-key-for-aes256"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Rate Limiting
    RATE_LIMIT_FREE_ANALYSES_PER_MONTH: int = 1
    RATE_LIMIT_PREMIUM_ANALYSES_PER_MONTH: int = 100
    RATE_LIMIT_PRO_ANALYSES_PER_MONTH: int = 500

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
