"""Aggregates every v1 endpoint router.

Every new feature module (auth, resumes, interviews, ...) adds one line here
and nowhere else — `main.py` never needs to change as the API surface grows,
and versioning a v2 later means adding `app/api/v2/` and a second prefix,
without touching v1 at all.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import health

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
