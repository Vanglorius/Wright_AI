from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "HireGenie"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/hiregenie"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Claude AI
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-sonnet-4-5-20250514"
    CLAUDE_MAX_TOKENS: int = 8192

    # Stripe
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    STRIPE_PRICE_STARTER: str = ""
    STRIPE_PRICE_PRO: str = ""
    STRIPE_PRICE_COACH: str = ""
    STRIPE_PRICE_SINGLE: str = ""

    # Auth
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    ALGORITHM: str = "HS256"

    # File upload
    MAX_RESUME_SIZE_MB: int = 10
    ALLOWED_RESUME_TYPES: list[str] = [".pdf", ".docx"]

    # Rate limiting
    FREE_TIER_MONTHLY_LIMIT: int = 2
    STARTER_TIER_MONTHLY_LIMIT: int = 10
    PRO_TIER_MONTHLY_LIMIT: int = 999  # effectively unlimited

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
