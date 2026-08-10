import redis.asyncio as redis
from typing import AsyncGenerator, Optional
from app.core.config import settings

# Global connection pool for Redis
redis_pool: Optional[redis.ConnectionPool] = None


def get_redis_pool() -> redis.ConnectionPool:
    global redis_pool
    if redis_pool is None:
        redis_pool = redis.ConnectionPool.from_url(
            settings.REDIS_URL,
            decode_responses=True,
        )
    return redis_pool


async def get_redis() -> AsyncGenerator[redis.Redis, None]:
    pool = get_redis_pool()
    client = redis.Redis(connection_pool=pool)
    try:
        yield client
    finally:
        await client.aclose()


async def blacklist_jti(redis_client: redis.Redis, jti: str, ttl_seconds: int) -> None:
    """Store blacklisted JTI in Redis with an expiration matching remaining token lifetime."""
    if ttl_seconds > 0:
        key = f"blacklist:{jti}"
        await redis_client.set(key, "true", ex=ttl_seconds)


async def is_jti_blacklisted(redis_client: redis.Redis, jti: str) -> bool:
    """Check if JTI exists in Redis blacklist."""
    key = f"blacklist:{jti}"
    result = await redis_client.get(key)
    return result is not None
