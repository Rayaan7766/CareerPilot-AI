# Milestone 1 — Project Foundation

Status: done. See the root README's [Roadmap](../../README.md#roadmap) for what's next.

## Goal

Stand up a working, tested, containerized full-stack skeleton — nothing feature-specific
yet — so every later milestone (auth, RAG, resume analysis, ...) lands on top of a
foundation that already has: config management, structured logging, error handling,
DB/cache wiring, a design system, and CI, rather than retrofitting those later.

## What's here

- **Backend** (`backend/`): FastAPI app factory, Pydantic Settings config, structured
  JSON logging with request-id correlation, a global exception hierarchy, async
  SQLAlchemy + async Redis clients, liveness/readiness probes, Alembic (async template,
  no models yet), pytest + ruff + mypy --strict.
- **Frontend** (`frontend/`): Vite + React 19 + TypeScript, Tailwind CSS v4 (CSS-first
  config, no `tailwind.config.js`), a custom "flight deck" design-token system using
  shadcn's variable naming convention, hand-authored `Button`/`Card` primitives, React
  Router + React Query + Axios, a status page that proves the stack end-to-end, vitest +
  React Testing Library + oxlint.
- **Infra**: `docker-compose.yml` (dev, hot reload) and `docker-compose.prod.yml`
  (built images, NGINX-fronted SPA), GitHub Actions CI (backend job, frontend job, image
  build job), a `Makefile` as the single entry point for every common command.

## Architecture decisions

- **Hand-rolled RAG, not LangChain/LlamaIndex chains** (applies from Milestone 3 on, decided
  now because it affects the dependency set): being able to say "I built the retrieval
  pipeline" beats "LangChain's retriever does that" in an interview, and it's one fewer
  heavy dependency to reason about.
- **SSE over WebSockets for token streaming** (Milestone 3+): the data only flows
  server → client for chat responses, which is exactly what SSE is for. WebSockets are
  reserved for the voice-mode stretch goal, which needs a real bidirectional channel.
  `WebSockets where appropriate` in the original spec — this is what "appropriate" excludes.
  Also: **rate limiting middleware plans to use Redis-backed token buckets**, not
  in-process counters, so limits hold up across multiple backend replicas.
- **Readiness vs. liveness are two endpoints**, not one, because they answer different
  questions for different consumers (see docstring in `app/api/v1/endpoints/health.py`).
- **CORS_ORIGINS is a `str`, not `list[str]`**, in `app/core/config.py` — see the comment
  there. Short version: pydantic-settings JSON-decodes list-typed env fields before any
  validator runs, so a plain comma-separated `.env` value raised at import time. A raw
  string field + a computed `cors_origins` property sidesteps it.
- **Design tokens use shadcn's variable names** (`--primary`, `--card`, `--muted`, ...)
  with our own values, not shadcn's default zinc/slate palette — so `npx shadcn add`
  components style correctly out of the box later, without inheriting the default look
  every shadcn tutorial has.

## Verified locally (not just "should work")

Real Postgres 16 + Redis 7 were installed and run in the build environment to verify
this end-to-end, not mocked:

- `uv run pytest` — 3/3 passing, 82% coverage, against the real services
- `uv run mypy app` (`--strict`) — clean
- `uv run ruff check .` / `ruff format --check .` — clean
- `npm run build` (`tsc -b && vite build`) — clean
- `npm run lint` (oxlint) — clean
- `npm run test` (vitest + RTL) — 2/2 passing
- Booted backend + Vite dev server together; confirmed the Vite proxy reaches the live
  backend and `/api/v1/health/ready` reports real `database: ok` / `redis: ok`

Real bugs this caught before they'd have hit a PR: the CORS_ORIGINS issue above, a
Starlette rename (`HTTP_422_UNPROCESSABLE_ENTITY` → `..._CONTENT`), a genuine mypy
variance error in the exception-handler registration, and a TypeScript 6 `baseUrl`
deprecation. All fixed; see git history for this milestone.

## Deliberately deferred

No auth, no domain models, no rate limiting, no caching logic, no CI secrets/deploy step
yet — all Milestone 2+. Nothing in this milestone accepts user input beyond query
parameters, so there's intentionally no input-validation story yet either.

## Full write-up

The complete 13-section milestone breakdown (architecture/security/performance/
scalability considerations, interview questions, etc.) is in the conversation this was
built in — this file is the durable summary, not a duplicate of that.
