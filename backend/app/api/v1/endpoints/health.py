"""Liveness and readiness probes.

Kept as two separate endpoints on purpose:

- `/health` (liveness) answers "is the process up?" — no dependency calls,
  so it can't fail because Postgres is slow, which is what you want backing
  a container orchestrator's restart decision.
- `/health/ready` (readiness) answers "can this instance actually serve
  traffic?" by checking the database and Redis, which is what you want
  backing a load balancer's routing decision.
"""

import logging

from fastapi import APIRouter
from sqlalchemy import text

from app.db.redis import get_redis
from app.db.session import engine

logger = logging.getLogger("app.health")

router = APIRouter()


@router.get("/health", summary="Liveness probe")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready", summary="Readiness probe (checks dependencies)")
async def readiness() -> dict[str, object]:
    checks: dict[str, str] = {}

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as exc:
        logger.warning("readiness_check_failed", extra={"dependency": "database"})
        checks["database"] = f"error: {exc}"

    try:
        redis = get_redis()
        await redis.ping()
        checks["redis"] = "ok"
    except Exception as exc:
        logger.warning("readiness_check_failed", extra={"dependency": "redis"})
        checks["redis"] = f"error: {exc}"

    overall = "ok" if all(value == "ok" for value in checks.values()) else "degraded"
    return {"status": overall, "checks": checks}
