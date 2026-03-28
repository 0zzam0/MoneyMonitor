# Code Conventions

## Purpose

This document defines the working conventions for MoneyMonitor so backend, frontend, and research work stays consistent as the project grows.

## Project Layout

- Backend runtime code lives under `src/app/`.
- Frontend runtime code lives under `frontend/src/`.
- API providers live under `src/app/integrations/<provider>/`.
- Domain services live under `src/app/services/`.
- API routes live under `src/app/api/`.
- Database models live under `src/app/db/models/`.
- API schemas live under `src/app/schemas/`.
- Test files mirror the runtime structure under `tests/` and `frontend/src/__tests__/`.
- Seed data and provider fixtures live under `assets/fixtures/`.
- Plans go under `docs/plans/`.
- Stable working references and team documents go under `docs/reference/`.

## Naming Rules

- Python files, functions, variables: `snake_case`
- TypeScript files: `kebab-case` or `snake_case` only when already established by the surrounding folder
- React components and Python classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Config file names: `kebab-case` where practical
- API route paths: lowercase with hyphen-separated nouns only when needed; keep existing route patterns stable once exposed

## Formatting Rules

- Python uses 4-space indentation.
- TypeScript, CSS, JSON, YAML use 2-space indentation.
- Stay ASCII by default unless the file already contains Korean copy or Unicode is clearly required.
- Keep functions focused and short. If a function grows past roughly 40-50 lines, split logic into helpers unless the flow becomes harder to read.
- Comments should explain intent, not restate the code.

## Backend Conventions

### API Layer

- Routers should stay thin.
- Validation and response shaping belong in `schemas/`.
- Business logic belongs in `services/`.
- Provider-specific behavior must not leak into route handlers.

### Services

- Services own orchestration, normalization handoff, and persistence flow.
- A service may call multiple integrations, but integrations should stay provider-specific and side-effect focused.
- Prefer returning plain dictionaries or typed schema-ready objects from services.

### Integrations

- Each provider gets its own folder under `src/app/integrations/`.
- Keep HTTP request code in provider clients.
- Keep payload mapping in provider normalizers.
- Never mix provider HTTP calls directly into route handlers or DB models.

### Database

- ORM models define durable domain entities only.
- Use Alembic for schema evolution.
- Do not silently depend on `create_all()` behavior when a change affects an existing deployed database.
- Provider identifiers that differ from internal tickers should be stored in mapping tables rather than hardcoded conversion rules.

## Frontend Conventions

- Use route-based screens under `frontend/src/routes/`.
- Shared layout and reusable UI blocks live under `frontend/src/components/`.
- Fetching and API contract helpers live under `frontend/src/lib/`.
- The UI is Korean-first. Preserve ticker symbols, market codes, and provider codes as-is.
- Favor explanation-first dashboards over raw terminal-style tables.
- Empty, loading, and error states must be visible for each major screen.
- Never put provider secrets, access tokens, or approval keys in frontend code or `VITE_*` variables.

## Data and Signal Conventions

- Keep normalized provider payloads close to the provider edge.
- Store raw provider facts first, then derive interpretation tags or narrative cards in service layers.
- V1 signals must remain rule-based and educational.
- Do not emit direct buy/sell language in API responses unless the product scope explicitly changes.
- Use soft interpretation tags such as `risk_off`, `usd_bullish`, `oil_sensitivity`, `bond_watch`, and `growth_slowdown`.

## Testing and Verification

- Add or update tests for every behavior change.
- Backend tests use `pytest`.
- Frontend tests use `vitest` and Testing Library.
- Before claiming work is complete, run the relevant verification commands, usually:
  - `make lint`
  - `make test`
  - `npm run build` when frontend behavior or config changed
  - `docker compose` smoke checks when runtime wiring changed

## Security Rules

- Never commit `.env`, live API keys, account numbers, or approval keys.
- KIS, Alpha Vantage, NewsAPI, and similar credentials must stay backend-only.
- Public GitHub history must contain placeholders only.
- Frontend code may consume only the backend's sanitized API.
- Treat KIS live trading or real-time credentials as private-operation scope, not public-demo scope.

## Documentation Rules

- Architecture or scope decisions belong in `docs/plans/`.
- Stable process, team, or engineering agreements belong in `docs/reference/`.
- When a convention changes, update this file in the same change set.
