# Backend MVP Design

**Date:** 2026-03-08
**Scope:** Macro/geo-market monitor backend MVP
**Status:** Approved

## Goal

Build a backend MVP that collects macro, market, and geopolitical event data; normalizes it into a consistent schema; stores it in PostgreSQL; computes rule-based investment signals; and exposes minimum REST APIs for downstream dashboards and simulations.

## Product Boundary

This MVP is not a prediction engine and not a full frontend product. It exists to prove that three data streams can be connected into a usable "event -> signal -> asset reaction" backend:

- Macro releases from FRED
- Market prices from Alpha Vantage
- News events from NewsAPI

The MVP should answer:

- What happened?
- What signal does it imply?
- Which assets are likely affected?
- What data can a future dashboard or simulator query?

## Chosen Constraints

- Delivery target: backend MVP only
- Database: PostgreSQL from day one
- External providers: FRED, Alpha Vantage, NewsAPI
- Runtime shape: FastAPI app with scheduled batch jobs and minimum REST APIs
- Signal generation: rule-based, not ML-based

## Rejected Alternatives

### Full-stack MVP first

Rejected because the repository is empty and the backend contract needs to stabilize before UI work.

### SQLite first

Rejected because the core domain already requires relational modeling for time series, events, signals, and portfolio scenarios. Starting with PostgreSQL reduces later schema churn.

### Worker/API split from day one

Rejected for MVP scope. Separate services add deployment and orchestration complexity before the core ingestion and signal model is proven.

## Architecture

The backend is a single FastAPI application organized into domain modules. It contains:

- HTTP APIs for querying assets, market data, macro data, events, signals, and saved portfolio scenarios
- Scheduler-driven ingestion jobs for each provider
- Normalization services that convert provider payloads into shared internal records
- A rule engine that materializes investment signals from normalized events and observations
- PostgreSQL persistence for durable domain data

This keeps the first version simple while preserving a clean split between adapters, domain services, and API surfaces.

## Data Flow

### 1. Ingestion

Scheduled jobs fetch:

- FRED series for CPI, unemployment rate, federal funds rate, US 2Y, US 10Y
- Alpha Vantage series for USD/KRW, DXY proxy, gold, S&P 500, Nasdaq 100, KOSPI proxy if supported, WTI, VIX
- NewsAPI articles matching curated keywords for CPI, FOMC, tariffs, sanctions, Middle East, China slowdown, oil supply disruptions

### 2. Normalization

Provider-specific payloads are mapped into shared internal structures with stable fields:

- `timestamp`
- `source`
- `category`
- `region`
- `asset_or_topic`
- `value`
- `unit`
- `importance_score`
- `raw_text`
- `tags`

Not every source fills every field. Numeric observations and article events use the same conceptual envelope, but persist into separate tables where needed.

### 3. Persistence

Normalized data is stored in PostgreSQL. Ingestion is idempotent where possible by enforcing uniqueness constraints per provider record identity or derived hashes.

### 4. Signal Generation

The signal engine reads recent macro observations and news events, applies configured rules, and writes signal records such as:

- `risk_off`
- `usd_bullish`
- `gold_bullish`
- `oil_shock`
- `inflation_risk`
- `growth_slowdown`

### 5. API Exposure

FastAPI exposes current and recent state so a dashboard or simulator can read from one backend contract.

## Domain Model

### Assets

Reference metadata for tracked instruments and benchmark series.

Core fields:

- `ticker`
- `name`
- `asset_type`
- `region`
- `currency`
- `safe_haven`
- `risk_asset`
- `inflation_hedge`
- `data_source`

### Market Observations

Time series for market instruments.

Core fields:

- `asset_id`
- `observed_at`
- `open`
- `high`
- `low`
- `close`
- `adjusted_close`
- `volume`
- `change_percent`
- `source`

### Macro Observations

Time series for economic indicators.

Core fields:

- `series_code`
- `name`
- `region`
- `observed_at`
- `value`
- `unit`
- `frequency`
- `source`

### Events

News and geopolitical event records.

Core fields:

- `event_id`
- `title`
- `summary`
- `occurred_at`
- `country`
- `region`
- `lat`
- `lon`
- `category`
- `severity`
- `source`
- `original_url`
- `raw_text`
- `tags`

### Signals

Materialized outputs from the rule engine.

Core fields:

- `signal_id`
- `event_id` nullable
- `signal_type`
- `confidence`
- `horizon`
- `direction`
- `strength`
- `rationale`
- `generated_at`

### Signal Rules

Declarative mappings between triggers and expected asset reactions.

Core fields:

- `rule_code`
- `trigger_type`
- `trigger_key`
- `signal_type`
- `asset_ticker`
- `expected_direction`
- `weight`
- `horizon`
- `enabled`

### Portfolio Scenarios

Saved hypothetical portfolios for future simulation use.

Core fields:

- `scenario_id`
- `name`
- `description`
- `created_at`

Associated items:

- `asset_id`
- `weight`

## API Surface

Minimum initial endpoints:

- `GET /health`
- `GET /assets`
- `GET /market/latest`
- `GET /market/history`
- `GET /macro/latest`
- `GET /macro/history`
- `GET /events`
- `GET /signals`
- `GET /portfolio-scenarios`
- `POST /portfolio-scenarios`
- `POST /internal/jobs/run/{job_name}`

`/internal/jobs/run/{job_name}` is intended for local development and manual verification, not public production use.

## Scheduling Model

Batch intervals are intentionally moderate:

- Market data: every 15 to 60 minutes depending on provider quotas
- Macro data: daily refresh with optional backfill endpoint
- News events: every 15 minutes
- Signal recomputation: after ingestion runs and via manual trigger

The system is optimized for situational awareness, not sub-second trading.

## Error Handling

- External API failures should fail the current provider job without crashing the entire app
- Retries should be bounded and logged
- Partial ingestion success is acceptable
- Duplicate events should be filtered using provider identifiers or normalized URL/title hashes
- Missing provider fields should degrade gracefully rather than abort normalization

## Security and Configuration

- API keys must come from environment variables
- No secrets are committed
- Raw provider payload persistence should be minimized to avoid storing unnecessary or sensitive content
- Fixtures and examples must redact account-like identifiers or tokens if later added

## Testing Strategy

The MVP requires automated coverage for the riskiest parts:

- Normalizer unit tests for each provider adapter
- Rule engine unit tests for signal generation
- API smoke tests for the minimum endpoints
- Database model tests for constraints and relationships
- Job-level tests that validate ingestion writes expected records using sample fixtures

## Suggested Repository Shape

```text
src/
  app/
    main.py
    api/
      assets.py
      market.py
      macro.py
      events.py
      signals.py
      portfolio_scenarios.py
      internal_jobs.py
    core/
      config.py
      logging.py
      scheduler.py
    db/
      base.py
      session.py
      models/
        asset.py
        market_observation.py
        macro_observation.py
        event.py
        signal.py
        signal_rule.py
        portfolio_scenario.py
    integrations/
      fred/
        client.py
        normalizer.py
      alpha_vantage/
        client.py
        normalizer.py
      newsapi/
        client.py
        normalizer.py
    services/
      ingestion/
        market.py
        macro.py
        news.py
      signal_engine.py
      portfolio_scenarios.py
    schemas/
      asset.py
      market.py
      macro.py
      event.py
      signal.py
      portfolio_scenario.py
tests/
  api/
  integrations/
  services/
  db/
assets/
  fixtures/
infra/
```

## Success Criteria

The backend MVP is successful when:

- Core provider data can be ingested on demand into PostgreSQL
- Normalized records exist for target macro, market, and event sources
- Rule-based signals are generated from those records
- REST endpoints return coherent data for a future dashboard
- The structure is ready for later frontend and simulator work without major backend redesign
