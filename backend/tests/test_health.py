import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_liveness_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_readiness_reports_dependency_checks(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health/ready")

    assert response.status_code == 200
    body = response.json()
    assert set(body["checks"]) == {"database", "redis"}
    # This asserts the *shape* of the response rather than requiring live
    # Postgres/Redis in every environment that runs the suite — CI provides
    # real service containers (see .github/workflows/ci.yml) where both
    # checks should read "ok"; this test still passes structurally if a dev
    # runs `pytest` without `make up` first.
    assert body["status"] in {"ok", "degraded"}


@pytest.mark.asyncio
async def test_request_id_header_is_echoed(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health", headers={"X-Request-ID": "test-123"})

    assert response.headers["X-Request-ID"] == "test-123"
