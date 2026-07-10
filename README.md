# CareerPilot AI

An AI career copilot: resume analysis, a RAG-grounded interview copilot, and structured
interview/company prep — built as a full-stack, production-shaped SaaS reference project.

**Status:** Milestone 1 of 7 (Project Foundation) — see [Roadmap](#roadmap).

## Stack

| Layer      | Choices                                                                 |
| ---------- | ------------------------------------------------------------------------ |
| Backend    | FastAPI, SQLAlchemy 2.0 (async), Alembic, PostgreSQL, Redis, uv           |
| Frontend   | React 19, TypeScript, Vite, Tailwind CSS v4, shadcn/ui, React Query       |
| AI         | OpenAI (GPT + embeddings), a hand-rolled retrieval pipeline over ChromaDB |
| Deployment | Docker, Docker Compose, NGINX, GitHub Actions                            |
| Testing    | Pytest, Vitest, React Testing Library, Playwright (from Milestone 4)      |

See [`docs/architecture.md`](docs/architecture.md) *(added starting Milestone 3, once
there's an architecture worth diagramming)* for the RAG pipeline and system design, and
[`docs/milestones/`](docs/milestones/) for a per-milestone build log.

## Quickstart

**Docker (recommended — matches CI exactly):**

```bash
git clone <this-repo>
cd careerpilot-ai
make up
```

- Frontend: <http://localhost:5173>
- Backend docs (Swagger): <http://localhost:8000/api/v1/docs>
- Backend readiness check: <http://localhost:8000/api/v1/health/ready>

**Native (no Docker) — needs local Postgres 16 and Redis 7:**

```bash
make install               # uv sync (backend) + npm install (frontend)
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
cd backend && uv run alembic upgrade head && uv run uvicorn app.main:app --reload &
cd frontend && npm run dev
```

Run `make help` for every available command.

## Project structure

```
careerpilot-ai/
├── backend/            FastAPI app (clean architecture — see below)
│   ├── app/
│   │   ├── api/v1/      Route handlers, versioned
│   │   ├── core/        Config, logging, exceptions — cross-cutting concerns
│   │   ├── db/          Engine/session (Postgres), client (Redis)
│   │   ├── middleware/  Request-context (request IDs, access logs)
│   │   ├── models/      SQLAlchemy ORM models          (from Milestone 2)
│   │   ├── schemas/      Pydantic request/response DTOs (from Milestone 2)
│   │   ├── services/    Business logic                  (from Milestone 2)
│   │   └── repositories/ Data-access layer               (from Milestone 2)
│   ├── alembic/         Migrations
│   └── tests/
├── frontend/            React SPA (Vite)
│   └── src/
│       ├── components/  ui/ (shadcn primitives), layout/
│       ├── pages/
│       ├── hooks/       React Query hooks per resource
│       ├── lib/         Axios client, cn() helper
│       └── providers/
├── nginx/               Production reverse-proxy config
├── docker-compose.yml       Local dev stack (hot reload)
├── docker-compose.prod.yml  Production-shaped stack (built images)
└── .github/workflows/ci.yml
```

### Why this layout

Each backend concern (routing, business logic, data access, cross-cutting config) has
its own directory so a new feature — say, the Resume Analyzer in Milestone 5 — adds one
file to `models/`, `schemas/`, `services/`, `repositories/`, and `api/v1/endpoints/`
rather than growing one increasingly tangled module. `app/api/v1/router.py` is the only
place that ever needs to know every route exists, which is also what makes a future
`app/api/v2/` additive rather than a rewrite.

## Testing

```bash
make test           # backend (pytest) + frontend (vitest)
make lint           # ruff + oxlint
make typecheck      # mypy + tsc
make ci             # everything CI runs, in one command
```

Backend tests need Postgres and Redis reachable (`make up`, or a local install) — see
`backend/tests/test_health.py` for how the readiness endpoint is exercised against the
real dependencies rather than mocks.

## Roadmap

| # | Milestone                     | Status      |
| - | ------------------------------ | ----------- |
| 1 | Project foundation             | ✅ Done      |
| 2 | Data layer & auth (JWT, RBAC)   | Next        |
| 3 | RAG core (upload → stream)      | Planned     |
| 4 | Interview Copilot UI            | Planned     |
| 5 | Resume Analyzer                 | Planned     |
| 6 | Dashboard & polish              | Planned     |
| 7 | Hardening (tests, CI/CD, docs)  | Planned     |

**Stretch**, once the core above ships: parameterized company-prep generator,
coding/system-design/behavioral coaches, GitHub analyzer, LinkedIn analyzer (pasted-text
based — see [Contributing](CONTRIBUTING.md) for why it isn't scraping-based), voice mode,
admin dashboard.

## Environment variables

See `backend/.env.example` and `frontend/.env.example` — every variable is documented
inline where it's declared.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

MIT — see [`LICENSE`](LICENSE).
