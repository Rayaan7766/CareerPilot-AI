# Contributing

This is primarily a solo portfolio project, but it follows real team conventions
throughout — partly because that's better practice, and partly because "why did you
structure it this way" is exactly the kind of question it should hold up to in an
interview.

## Branches & commits

- Branch per milestone/feature: `milestone-2-auth`, `fix/cors-origins-parsing`.
- [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`,
  `test:`, `chore:`, `refactor:`. Each milestone's commit message in this repo's history
  follows this convention — see the git log for real examples.
- One logical change per commit; keep `WIP` commits out of `main`.

## Before opening a PR (or merging to `main` solo)

```bash
make ci     # lint + typecheck + test, backend and frontend
```

CI runs the same commands, so this should never surprise you.

## Design decisions worth knowing before you touch things

- **RAG pipeline is hand-rolled**, not built on LangChain/LlamaIndex chains (see
  Milestone 3). If you're extending retrieval, that's intentional — don't reach for a
  framework abstraction without a specific reason to.
- **CORS_ORIGINS is a plain comma-separated string**, not a `list[str]` field, in
  `backend/app/core/config.py`. This works around a pydantic-settings quirk where
  list-typed fields are JSON-decoded before any validator runs. See the comment there
  before "fixing" it back to a list.
- **LinkedIn Analyzer (stretch)** is scoped as "paste your own profile text," not
  profile lookup by URL. LinkedIn has no public API for arbitrary profile data, and
  scraping it violates their Terms of Service.
- **Streaming uses Server-Sent Events**, not WebSockets, everywhere the data only flows
  server → client (chat token streaming). WebSockets are reserved for the voice-mode
  stretch goal, which genuinely needs bidirectional audio.

## Code style

Both linters run in CI and are treated as a hard gate, not a suggestion:

- Backend: `ruff check` + `ruff format --check` + `mypy --strict`
- Frontend: `oxlint` + `tsc -b`
