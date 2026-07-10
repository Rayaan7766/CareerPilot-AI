.PHONY: help up down logs backend-shell frontend-shell \
        install migrate migrate-new lint format typecheck test test-backend test-frontend \
        ci clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

## --- Local stack (Docker Compose) ---

up: ## Start Postgres, Redis, backend (hot reload), and frontend (dev server)
	docker compose up --build

down: ## Stop and remove containers (keeps named volumes / data)
	docker compose down

logs: ## Tail logs from every service
	docker compose logs -f

backend-shell: ## Shell into the running backend container
	docker compose exec backend bash

frontend-shell: ## Shell into the running frontend container
	docker compose exec frontend sh

## --- Dependencies ---

install: ## Install backend + frontend dependencies for native (non-Docker) development
	cd backend && uv sync --group dev
	cd frontend && npm install

## --- Database ---

migrate: ## Apply all pending Alembic migrations
	cd backend && uv run alembic upgrade head

migrate-new: ## Autogenerate a new Alembic migration; usage: make migrate-new msg="add users table"
	cd backend && uv run alembic revision --autogenerate -m "$(msg)"

## --- Quality gates (mirrors .github/workflows/ci.yml) ---

lint: ## Lint backend (ruff) and frontend (oxlint)
	cd backend && uv run ruff check .
	cd frontend && npm run lint

format: ## Auto-format backend (ruff) and frontend (oxlint --fix)
	cd backend && uv run ruff format .
	cd frontend && npx oxlint --fix

typecheck: ## Type-check backend (mypy) and frontend (tsc)
	cd backend && uv run mypy app
	cd frontend && npx tsc -b --noEmit

test-backend: ## Run backend tests with coverage (needs Postgres/Redis — see `make up`)
	cd backend && uv run pytest

test-frontend: ## Run frontend tests
	cd frontend && npm run test

test: test-backend test-frontend ## Run the full test suite

ci: lint typecheck test ## Everything CI runs, in one command

clean: ## Remove local build/cache artifacts (not Docker volumes — see `docker compose down -v` for that)
	rm -rf backend/.venv backend/.pytest_cache backend/.mypy_cache backend/.ruff_cache backend/htmlcov backend/.coverage
	rm -rf frontend/node_modules frontend/dist
