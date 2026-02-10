"""FareGenie application factory."""

import logging
import sys

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from faregenie.app.api.v1.routes import analysis, auth, monitoring, users
from faregenie.app.api.v1.schemas import HealthResponse
from faregenie.app.config import settings


def configure_logging() -> None:
    """Set up structured JSON logging via structlog."""
    log_level = logging.DEBUG if settings.debug else logging.INFO
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer() if settings.debug else structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    configure_logging()

    application = FastAPI(
        title=settings.app_name,
        description="AI-Powered Flight Pricing Intelligence — Beat the algorithm. Save on every flight.",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    api_prefix = settings.api_v1_prefix
    application.include_router(auth.router, prefix=api_prefix)
    application.include_router(users.router, prefix=api_prefix)
    application.include_router(analysis.router, prefix=api_prefix)
    application.include_router(monitoring.router, prefix=api_prefix)

    # Health check endpoint
    @application.get("/health", response_model=HealthResponse, tags=["Health"])
    async def health_check():
        """Health check verifying connectivity to all critical services."""
        db_status = "unknown"
        redis_status = "unknown"

        # Check database
        try:
            from sqlalchemy import text
            from faregenie.app.db import async_session

            async with async_session() as session:
                await session.execute(text("SELECT 1"))
                db_status = "healthy"
        except Exception as e:
            db_status = f"unhealthy: {e}"

        # Check Redis
        try:
            import redis as redis_lib

            r = redis_lib.from_url(settings.redis_url)
            r.ping()
            redis_status = "healthy"
        except Exception as e:
            redis_status = f"unhealthy: {e}"

        overall = "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded"

        return HealthResponse(
            status=overall,
            version="1.0.0",
            database=db_status,
            redis=redis_status,
        )

    @application.get("/", tags=["Root"])
    async def root():
        return {
            "name": "FareGenie",
            "tagline": "Beat the algorithm. Save on every flight.",
            "version": "1.0.0",
            "docs": "/docs",
        }

    return application


app = create_app()
