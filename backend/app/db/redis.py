"""Redis connection pool.

A single connection pool is created per process; `get_redis()` hands out a
lightweight `Redis` client bound to that pool (constructing a `Redis` object
is cheap — it does not open a new connection). Later milestones use this for
caching, rate-limit counters, and as the Celery broker/result backend.
"""

from redis.asyncio import ConnectionPool, Redis

from app.core.config import settings

_pool = ConnectionPool.from_url(settings.REDIS_URL, decode_responses=True)


def get_redis() -> Redis:
    return Redis(connection_pool=_pool)
