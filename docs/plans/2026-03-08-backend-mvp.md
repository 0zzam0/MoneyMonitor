# Backend MVP Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a FastAPI-based backend MVP that ingests macro, market, and news event data into PostgreSQL, generates rule-based investment signals, and exposes minimum REST APIs for querying the resulting state.

**Architecture:** Use a single Python service under `src/` with clear boundaries between API routes, provider integrations, domain services, and persistence. Keep ingestion provider-specific at the edge, normalize into internal models, and materialize signals through a rule engine backed by declarative rule data.

**Tech Stack:** Python, FastAPI, SQLAlchemy, PostgreSQL, Alembic, APScheduler, pytest, httpx/TestClient, Pydantic settings

---

### Task 1: Bootstrap project metadata and Python toolchain

**Files:**
- Create: `pyproject.toml`
- Create: `Makefile`
- Create: `src/app/__init__.py`
- Create: `tests/__init__.py`

**Step 1: Write the failing test**

```python
def test_placeholder_bootstrap():
    assert False, "Project metadata not configured"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/__init__.py -v`
Expected: FAIL because the placeholder assertion is false or the test target does not exist yet.

**Step 3: Write minimal implementation**

Create `pyproject.toml` with FastAPI, SQLAlchemy, Alembic, APScheduler, psycopg, pytest, and linting dependencies. Create `Makefile` targets `setup`, `dev`, `lint`, and `test`. Create package markers in `src/app/__init__.py` and `tests/__init__.py`.

**Step 4: Run test to verify it passes**

Run: `pytest -q`
Expected: PASS after replacing the placeholder with a real bootstrap sanity test or removing it in favor of real tests added in later tasks.

**Step 5: Commit**

```bash
git add pyproject.toml Makefile src/app/__init__.py tests/__init__.py
git commit -m "chore: bootstrap backend project"
```

### Task 2: Add application configuration and startup shell

**Files:**
- Create: `src/app/main.py`
- Create: `src/app/core/config.py`
- Create: `src/app/core/logging.py`
- Create: `src/app/api/__init__.py`
- Test: `tests/api/test_health.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_returns_ok():
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_health.py -v`
Expected: FAIL with import errors because `app.main` and `/health` do not exist yet.

**Step 3: Write minimal implementation**

Add Pydantic settings for environment variables, basic logging setup, and a FastAPI app exposing `GET /health` returning `{"status": "ok"}`.

**Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_health.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/main.py src/app/core/config.py src/app/core/logging.py src/app/api/__init__.py tests/api/test_health.py
git commit -m "feat: add application startup and health endpoint"
```

### Task 3: Set up database base, session management, and initial models

**Files:**
- Create: `src/app/db/base.py`
- Create: `src/app/db/session.py`
- Create: `src/app/db/models/asset.py`
- Create: `src/app/db/models/market_observation.py`
- Create: `src/app/db/models/macro_observation.py`
- Create: `src/app/db/models/event.py`
- Create: `src/app/db/models/signal.py`
- Create: `src/app/db/models/signal_rule.py`
- Create: `src/app/db/models/portfolio_scenario.py`
- Create: `tests/db/test_models.py`

**Step 1: Write the failing test**

```python
from app.db.models.asset import Asset
from app.db.models.signal_rule import SignalRule


def test_models_expose_expected_tablenames():
    assert Asset.__tablename__ == "assets"
    assert SignalRule.__tablename__ == "signal_rules"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/db/test_models.py -v`
Expected: FAIL because the ORM model modules do not exist yet.

**Step 3: Write minimal implementation**

Create a shared SQLAlchemy declarative base, session factory, and ORM models for assets, market observations, macro observations, events, signals, signal rules, portfolio scenarios, and scenario items with the minimum relationships and uniqueness constraints described in the design.

**Step 4: Run test to verify it passes**

Run: `pytest tests/db/test_models.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/db/base.py src/app/db/session.py src/app/db/models tests/db/test_models.py
git commit -m "feat: add database models for backend domain"
```

### Task 4: Add Alembic configuration and initial schema migration

**Files:**
- Create: `alembic.ini`
- Create: `alembic/env.py`
- Create: `alembic/script.py.mako`
- Create: `alembic/versions/20260308_0001_initial_schema.py`
- Modify: `src/app/db/base.py`
- Test: `tests/db/test_migrations.py`

**Step 1: Write the failing test**

```python
def test_initial_migration_module_exists():
    from alembic.versions import _20260308_0001_initial_schema  # noqa: F401
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/db/test_migrations.py -v`
Expected: FAIL because Alembic files and the initial revision do not exist yet.

**Step 3: Write minimal implementation**

Configure Alembic to load metadata from the application models and add an initial migration that creates all MVP tables and indexes.

**Step 4: Run test to verify it passes**

Run: `pytest tests/db/test_migrations.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add alembic.ini alembic src/app/db/base.py tests/db/test_migrations.py
git commit -m "feat: add initial database migration"
```

### Task 5: Seed tracked assets and signal rules

**Files:**
- Create: `src/app/services/bootstrap_seed.py`
- Create: `assets/fixtures/seed_assets.json`
- Create: `assets/fixtures/seed_signal_rules.json`
- Test: `tests/services/test_bootstrap_seed.py`

**Step 1: Write the failing test**

```python
def test_seed_payload_contains_core_assets():
    from app.services.bootstrap_seed import load_seed_assets

    assets = load_seed_assets()
    tickers = {asset["ticker"] for asset in assets}

    assert {"USDKRW", "DXY", "GOLD", "SPY", "QQQ", "US10Y", "WTI", "VIX"} <= tickers
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/services/test_bootstrap_seed.py -v`
Expected: FAIL because the seed service and fixtures do not exist yet.

**Step 3: Write minimal implementation**

Add JSON fixtures for initial tracked assets and rule definitions plus a small service that loads and validates them for database seeding.

**Step 4: Run test to verify it passes**

Run: `pytest tests/services/test_bootstrap_seed.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/services/bootstrap_seed.py assets/fixtures/seed_assets.json assets/fixtures/seed_signal_rules.json tests/services/test_bootstrap_seed.py
git commit -m "feat: add seed data for assets and signal rules"
```

### Task 6: Implement FRED client and macro normalization

**Files:**
- Create: `src/app/integrations/fred/client.py`
- Create: `src/app/integrations/fred/normalizer.py`
- Create: `src/app/services/ingestion/macro.py`
- Test: `tests/integrations/test_fred_normalizer.py`
- Test: `assets/fixtures/fred_series_observations.json`

**Step 1: Write the failing test**

```python
from app.integrations.fred.normalizer import normalize_fred_observations


def test_normalize_fred_observations_maps_series_to_internal_shape(fred_payload):
    records = normalize_fred_observations("CPIAUCSL", fred_payload)

    assert records[0]["series_code"] == "CPIAUCSL"
    assert "observed_at" in records[0]
    assert "value" in records[0]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/integrations/test_fred_normalizer.py -v`
Expected: FAIL because the client, normalizer, and fixture do not exist yet.

**Step 3: Write minimal implementation**

Add a FRED client wrapper, a normalizer that maps series payloads into macro observation records, and an ingestion service that upserts them into the database.

**Step 4: Run test to verify it passes**

Run: `pytest tests/integrations/test_fred_normalizer.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/integrations/fred src/app/services/ingestion/macro.py tests/integrations/test_fred_normalizer.py assets/fixtures/fred_series_observations.json
git commit -m "feat: add fred macro ingestion"
```

### Task 7: Implement Alpha Vantage client and market normalization

**Files:**
- Create: `src/app/integrations/alpha_vantage/client.py`
- Create: `src/app/integrations/alpha_vantage/normalizer.py`
- Create: `src/app/services/ingestion/market.py`
- Test: `tests/integrations/test_alpha_vantage_normalizer.py`
- Test: `assets/fixtures/alpha_vantage_daily_adjusted.json`

**Step 1: Write the failing test**

```python
from app.integrations.alpha_vantage.normalizer import normalize_daily_adjusted_series


def test_normalize_daily_adjusted_series_maps_market_observation(alpha_vantage_payload):
    records = normalize_daily_adjusted_series("SPY", alpha_vantage_payload)

    assert records[0]["ticker"] == "SPY"
    assert "close" in records[0]
    assert "observed_at" in records[0]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/integrations/test_alpha_vantage_normalizer.py -v`
Expected: FAIL because the adapter and fixture do not exist yet.

**Step 3: Write minimal implementation**

Add an Alpha Vantage client wrapper, market series normalizer, and ingestion service that resolves assets and upserts market observations.

**Step 4: Run test to verify it passes**

Run: `pytest tests/integrations/test_alpha_vantage_normalizer.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/integrations/alpha_vantage src/app/services/ingestion/market.py tests/integrations/test_alpha_vantage_normalizer.py assets/fixtures/alpha_vantage_daily_adjusted.json
git commit -m "feat: add alpha vantage market ingestion"
```

### Task 8: Implement NewsAPI client and event normalization

**Files:**
- Create: `src/app/integrations/newsapi/client.py`
- Create: `src/app/integrations/newsapi/normalizer.py`
- Create: `src/app/services/ingestion/news.py`
- Test: `tests/integrations/test_newsapi_normalizer.py`
- Test: `assets/fixtures/newsapi_articles.json`

**Step 1: Write the failing test**

```python
from app.integrations.newsapi.normalizer import normalize_articles


def test_normalize_articles_maps_event_shape(newsapi_payload):
    records = normalize_articles(newsapi_payload)

    assert records[0]["title"]
    assert records[0]["category"] in {"news", "geopolitics", "macro", "energy"}
    assert "occurred_at" in records[0]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/integrations/test_newsapi_normalizer.py -v`
Expected: FAIL because the adapter and fixture do not exist yet.

**Step 3: Write minimal implementation**

Add a NewsAPI client wrapper, keyword/tag-based normalizer, and ingestion service that deduplicates events before inserting them.

**Step 4: Run test to verify it passes**

Run: `pytest tests/integrations/test_newsapi_normalizer.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/integrations/newsapi src/app/services/ingestion/news.py tests/integrations/test_newsapi_normalizer.py assets/fixtures/newsapi_articles.json
git commit -m "feat: add news event ingestion"
```

### Task 9: Implement rule-based signal engine

**Files:**
- Create: `src/app/services/signal_engine.py`
- Test: `tests/services/test_signal_engine.py`

**Step 1: Write the failing test**

```python
from app.services.signal_engine import build_signals_for_event


def test_middle_east_event_emits_oil_and_risk_off_signals():
    event = {
        "category": "geopolitics",
        "region": "MiddleEast",
        "tags": ["oil", "conflict"],
        "severity": 0.9,
    }

    signals = build_signals_for_event(event, rules=[])

    assert any(signal["signal_type"] == "oil_shock" for signal in signals)
    assert any(signal["signal_type"] == "risk_off" for signal in signals)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/services/test_signal_engine.py -v`
Expected: FAIL because the signal engine does not exist yet.

**Step 3: Write minimal implementation**

Implement deterministic signal derivation from events and macro deltas using declarative rules and simple confidence/strength scoring.

**Step 4: Run test to verify it passes**

Run: `pytest tests/services/test_signal_engine.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/services/signal_engine.py tests/services/test_signal_engine.py
git commit -m "feat: add rule based signal engine"
```

### Task 10: Add scheduler wiring and manual job triggers

**Files:**
- Create: `src/app/core/scheduler.py`
- Create: `src/app/api/internal_jobs.py`
- Test: `tests/api/test_internal_jobs.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_manual_job_trigger_rejects_unknown_job():
    client = TestClient(app)
    response = client.post("/internal/jobs/run/does-not-exist")

    assert response.status_code == 404
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_internal_jobs.py -v`
Expected: FAIL because the internal jobs route and scheduler registry do not exist yet.

**Step 3: Write minimal implementation**

Add APScheduler setup, a named job registry for macro, market, news, and signal refresh tasks, and an internal endpoint to run known jobs manually.

**Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_internal_jobs.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/core/scheduler.py src/app/api/internal_jobs.py tests/api/test_internal_jobs.py
git commit -m "feat: add scheduler and manual job triggers"
```

### Task 11: Add public query schemas and API routes

**Files:**
- Create: `src/app/schemas/asset.py`
- Create: `src/app/schemas/market.py`
- Create: `src/app/schemas/macro.py`
- Create: `src/app/schemas/event.py`
- Create: `src/app/schemas/signal.py`
- Create: `src/app/schemas/portfolio_scenario.py`
- Create: `src/app/api/assets.py`
- Create: `src/app/api/market.py`
- Create: `src/app/api/macro.py`
- Create: `src/app/api/events.py`
- Create: `src/app/api/signals.py`
- Create: `src/app/api/portfolio_scenarios.py`
- Modify: `src/app/main.py`
- Test: `tests/api/test_query_endpoints.py`

**Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_assets_endpoint_returns_list():
    client = TestClient(app)
    response = client.get("/assets")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_query_endpoints.py -v`
Expected: FAIL because the route modules and response schemas do not exist yet.

**Step 3: Write minimal implementation**

Create response schemas and route handlers for assets, latest market snapshots, macro observations, events, signals, and portfolio scenario CRUD with database-backed queries.

**Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_query_endpoints.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/schemas src/app/api src/app/main.py tests/api/test_query_endpoints.py
git commit -m "feat: add public backend query endpoints"
```

### Task 12: Add portfolio scenario service layer

**Files:**
- Create: `src/app/services/portfolio_scenarios.py`
- Modify: `src/app/api/portfolio_scenarios.py`
- Test: `tests/services/test_portfolio_scenarios.py`

**Step 1: Write the failing test**

```python
from app.services.portfolio_scenarios import validate_weights


def test_validate_weights_requires_100_percent_total():
    items = [{"ticker": "SPY", "weight": 0.6}, {"ticker": "GOLD", "weight": 0.3}]

    assert validate_weights(items) is False
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/services/test_portfolio_scenarios.py -v`
Expected: FAIL because the service does not exist yet.

**Step 3: Write minimal implementation**

Add portfolio scenario validation and persistence helpers, then route creation through that service layer.

**Step 4: Run test to verify it passes**

Run: `pytest tests/services/test_portfolio_scenarios.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/services/portfolio_scenarios.py src/app/api/portfolio_scenarios.py tests/services/test_portfolio_scenarios.py
git commit -m "feat: add portfolio scenario service"
```

### Task 13: Add developer documentation and environment example

**Files:**
- Create: `README.md`
- Create: `.env.example`
- Modify: `Makefile`
- Test: `tests/api/test_health.py`

**Step 1: Write the failing test**

```python
from pathlib import Path


def test_env_example_exists():
    assert Path(".env.example").exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_health.py tests/api/test_query_endpoints.py -v`
Expected: FAIL because `.env.example` and final documented setup are not complete yet.

**Step 3: Write minimal implementation**

Document local setup, required environment variables, available Make targets, supported providers, and manual job execution. Add `.env.example` with placeholder keys and database URL variables.

**Step 4: Run test to verify it passes**

Run: `pytest -v`
Expected: PASS

**Step 5: Commit**

```bash
git add README.md .env.example Makefile
git commit -m "docs: add backend setup and configuration guide"
```

### Task 14: Final verification and branch hygiene

**Files:**
- Modify: `docs/plans/2026-03-08-backend-mvp.md`

**Step 1: Write the failing test**

No new code test. This task is verification-only.

**Step 2: Run test to verify current behavior**

Run: `make lint`
Expected: PASS

Run: `make test`
Expected: PASS

Run: `git status --short`
Expected: clean working tree except for intentional plan note updates

**Step 3: Write minimal implementation**

Update the plan file with any deviations discovered during implementation, without changing the validated goal or architecture.

**Step 4: Run test to verify it passes**

Run: `make lint && make test`
Expected: PASS

**Step 5: Commit**

```bash
git add docs/plans/2026-03-08-backend-mvp.md
git commit -m "chore: finalize backend mvp implementation notes"
```

## Implementation Notes

- The FastAPI lifespan now starts a real APScheduler `BackgroundScheduler` and shuts it down cleanly on app exit, rather than exposing only a manual job registry.
- The `make dev` target exports `PYTHONPATH=src` so the source-layout app can boot without requiring an editable install first.
- Settings parsing was hardened so unrelated shell values such as `DEBUG=release` do not crash local development or test runs; unknown debug strings now fall back to `False`.
- The default local PostgreSQL URL now targets `postgresql+psycopg:///moneymonitor`, which matches a plain `createdb moneymonitor` setup better than a hard-coded `postgres` role/password.
- The original backend-only scope expanded into a guided dashboard implementation. The repository now includes a React Router frontend, Docker Compose runtime, dashboard aggregation APIs, expanded asset metadata, and provider-symbol mappings to support KR/US monitoring use cases.
- Alpha Vantage ingestion was adjusted to work with the free-plan daily series endpoint instead of assuming premium adjusted data availability.
- NewsAPI normalization now avoids persisting long article URLs into short `external_id` columns, which removed a real ingestion failure during live testing.
- KIS and Open DART integrations were added as optional provider layers for KR market data and KR reference metadata. Their use is kept behind backend-only configuration so secrets do not cross into the frontend.
- Section 3 real-time delivery is implemented with `KIS websocket -> FastAPI backend -> SSE -> frontend`, using in-memory KR live quote snapshots to patch dashboard payloads at read time.
- Local verification and runtime operations on macOS should use `python3 -m pip` or `pip3` rather than assuming an unqualified `pip` binary.

## Completion Update (2026-03-22)

The original plan has been materially completed and extended beyond the initial backend-only target:

- backend MVP APIs are present
- dashboard aggregate APIs are present
- frontend monitoring UI is present
- Docker runtime is present
- KR real-time streaming path is present

For the dated implementation snapshot, section 2/3 outcome, and sub-agent agreement summary, see:

- `docs/plans/2026-03-22-guided-dashboard-wrapup.md`
