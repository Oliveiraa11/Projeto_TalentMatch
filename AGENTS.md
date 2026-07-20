# Agent Instructions for TalentMatch

## Purpose
This file helps AI coding agents understand the project structure, conventions, and development workflow so they can make safe, effective changes.

## Key Project Facts
- Python backend using NiceGUI and FastAPI.
- PostgreSQL is the production database; Docker Compose is the preferred runtime.
- Migrations are managed by Alembic in `alembic/`.
- The UI follows a Stitch-inspired blue design system. See `docs/stitch_screen_map.md` and `docs/layout_gap_analysis.md`.

## Development and validation rules
- Always run tests after code changes.
- Do not modify passwords or `.env` files in source control.
- Do not delete or remove existing functionality unless the user explicitly approves a refactor.
- Before making any database schema or migration change, explain the change and its impact.
- Use Docker Compose to run and validate the project whenever possible.

## Recommended commands
- `docker compose up --build`
- `docker compose exec app pytest -q`
- `docker compose exec app ruff check .`

## Important file locations
- `README.md` — project overview, local setup, Docker usage, tests, and limitations.
- `app/components/layout.py` — shared UI shell and layout patterns.
- `app/pages/routes.py` — NiceGUI page route registration.
- `app/database/session.py` and `app/database/seed.py` — database setup and seed data.
- `alembic/versions/` — database migrations.
- `tests/` — core test coverage for domain, matching, security, and seed logic.

## Behavior expectations
- Prefer incremental changes that preserve current features.
- Keep styling consistent with the existing blue Stitch theme.
- Preserve environment secrets in local `.env` or CI secrets, not in code.
- When possible, reference `README.md` or `docs/` rather than duplicating existing documentation.
