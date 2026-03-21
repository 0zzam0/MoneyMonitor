# MoneyMonitor

Backend MVP for macro, market, and geopolitical monitoring.

## Setup

```bash
cp .env.example .env
make setup
make test
```

## Run

```bash
make dev
```

The API starts with:

- `GET /health`
- `GET /assets`
- `GET /signals`
- `GET /market/latest`
- `GET /macro/latest`
- `GET /events`
- `GET /portfolio-scenarios`
- `POST /portfolio-scenarios`
- `POST /internal/jobs/run/{job_name}`

## Provider Scope

- FRED for macro series
- Alpha Vantage for market series
- NewsAPI for event/news ingestion

## Current Status

- FastAPI app bootstrapped
- PostgreSQL schema and Alembic baseline added
- Seed-backed API contracts available
- Provider normalizers and ingestion services implemented
- Manual job triggers wired to ingestion and signal refresh services
