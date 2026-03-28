# Repository Guidelines

MoneyMonitor is being bootstrapped as a lightweight financial telemetry toolkit. Follow these guardrails so every new module or automation arrives in a predictable shape that other agents can extend without rework.

## Project Structure & Module Organization
Keep runtime code under `src/`, mirroring features by domain (for example `src/features/transactions`, `src/features/budgets`, `src/features/alerts`). Shared helpers live in `src/lib`, while adapters to banks or APIs sit in `src/integrations/<provider>`. Place tests in `tests/` using the same folder names, stash fixtures in `assets/`, and keep deployment definitions or Terraform in `infra/`. Repo-level configs (`pyproject.toml`, `package.json`, `.prettierrc`) stay at the root so tooling can autodiscover them.

## Build, Test, and Development Commands
Run the Make targets below from the repository root:
```
make setup   # install dependencies into .venv or node_modules
make dev     # start the MoneyMonitor API/CLI with autoreload
make lint    # run formatters (black, isort, prettier) and static checks (ruff, eslint)
make test    # execute the full automated suite
```
Drop heavier workflows into `scripts/` and have the Make target delegate to them.

## Coding Style & Naming Conventions
Default to 4-space indentation for Python and 2-space indentation for TypeScript/JSON. Use snake_case for files and functions, PascalCase for classes and React components, and kebab-case for configs. Run Black+Ruff on Python code and Prettier+ESLint on TypeScript before opening a PR. Favor pure helpers for calculations and keep functions under ~40 lines.

## Testing Guidelines
Author unit tests in `tests/<module>/test_<behavior>.py` (or `<behavior>.spec.ts` for TypeScript) and aim for 85% line coverage on calculations, import pipelines, and alerting logic. Prefer pytest and snapshots for numerical fixtures; for CLI interactions add smoke checks via `tests/integration/` that execute commands with sample CSVs from `assets/examples`. Document API fakes inside `tests/fixtures/README.md`.

## Commit & Pull Request Guidelines
Use Conventional Commits (`feat:`, `fix:`, `chore:`, `refactor:`) so release notes can be generated automatically. Each PR should explain the business outcome, list key commands run (tests, lint), and link to the related Linear/Jira issue. Attach console output or screenshots when touching reporting views or CLI UX, label breaking schema changes with `!`, and keep PRs under ~500 lines of reviewable code.

## Security & Configuration Tips
Never commit `.env` or credential exports; store shared secrets in 1Password and load them via `cp env.example .env.local`. Mask account numbers in fixtures, redact API responses before persisting them, rotate tokens used in integration tests quarterly, and include a risk note with every `infra/` change.

## Reference Documents
Use the following project references alongside this file when the work requires more specific local guidance:

- `docs/reference/code-conventions.md` for repository-specific code layout, formatting, frontend/backend boundaries, testing expectations, and secret-handling rules
- `docs/reference/team-roles.md` for current sub-agent role ownership, decision boundaries, and handoff expectations across backend, frontend, research, and design work

## Session Onboarding Order
When a new Codex session starts, read project documents in this order before making assumptions about direction or architecture:

1. `AGENTS.md`
2. `docs/reference/code-conventions.md`
3. `docs/reference/team-roles.md`
4. `docs/plans/2026-03-22-guided-dashboard-wrapup.md`
5. `docs/plans/2026-03-08-backend-mvp.md`

Use this sequence as the default orientation path:

- `AGENTS.md` sets repository rules and operating constraints
- `code-conventions.md` explains the actual local code layout and implementation conventions
- `team-roles.md` explains current sub-agent ownership and decision boundaries
- `2026-03-22-guided-dashboard-wrapup.md` captures the latest delivered state, section outcomes, and current system shape
- `2026-03-08-backend-mvp.md` captures the longer-running implementation plan and deviations from the original backend-only scope
