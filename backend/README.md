# CareerPilot AI — Backend

FastAPI backend for CareerPilot AI. See the root [`README.md`](../README.md) for the
full project quickstart. Backend-specific developer notes will grow here milestone by
milestone (this file is intentionally minimal in Milestone 1).

## Quickstart

```bash
cd backend
uv sync --group dev
cp .env.example .env
uv run uvicorn app.main:app --reload
```

Then visit `http://localhost:8000/api/v1/docs`.
