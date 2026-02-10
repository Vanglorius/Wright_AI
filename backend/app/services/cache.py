"""Redis caching layer for analytics data and reports."""

import json
import logging
from typing import Any, Optional

import redis.asyncio as redis

from app.config import get_settings

logger = logging.getLogger(__name__)

_redis_client: Optional[redis.Redis] = None


async def get_redis() -> redis.Redis:
    """Get or create the Redis client."""
    global _redis_client
    if _redis_client is None:
        settings = get_settings()
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def cache_get(key: str) -> Optional[dict]:
    """Get a cached value by key."""
    try:
        r = await get_redis()
        value = await r.get(key)
        if value:
            return json.loads(value)
        return None
    except Exception as e:
        logger.warning(f"Cache get failed for {key}: {e}")
        return None


async def cache_set(key: str, value: Any, ttl_seconds: int = 86400) -> None:
    """Set a cached value with TTL (default 24 hours)."""
    try:
        r = await get_redis()
        await r.setex(key, ttl_seconds, json.dumps(value, default=str))
    except Exception as e:
        logger.warning(f"Cache set failed for {key}: {e}")


async def cache_delete(key: str) -> None:
    """Delete a cached value."""
    try:
        r = await get_redis()
        await r.delete(key)
    except Exception as e:
        logger.warning(f"Cache delete failed for {key}: {e}")


# Cache key builders
def channel_data_key(channel_id: str) -> str:
    return f"channel_data:{channel_id}"


def report_key(job_id: str) -> str:
    return f"report:{job_id}"


def pipeline_status_key(job_id: str) -> str:
    return f"pipeline_status:{job_id}"
