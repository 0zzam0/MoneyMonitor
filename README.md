# MoneyMonitor

Guided macro monitor dashboard for tracking Korean and US ETFs, market regime changes, and the assets most affected by political or economic events.

## Setup

```bash
cp .env.example .env
make setup
make test
```

`DATABASE_URL` defaults to `postgresql+psycopg:///moneymonitor`, which matches a local `createdb moneymonitor` workflow on macOS/Postgres.app-style setups. Override it in `.env` if your local role or host differs.

## Local Development

Run the backend:

```bash
make dev
```

Run the frontend in a second terminal:

```bash
npm run dev
```

The dashboard is served at `http://localhost:5173`, and Vite proxies `/api/*` requests to the FastAPI app on `http://localhost:8000`.

## Docker Stack

Bring up the full stack with Postgres, FastAPI, and the React dashboard:

```bash
docker compose up --build
```

Services:

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- Postgres: `localhost:5432`

The compose stack uses a container-safe database URL while leaving `.env.example` optimized for local `createdb moneymonitor`.

## API Surface

- `GET /health`
- `GET /assets`
- `GET /dashboard/overview`
- `GET /dashboard/assets`
- `GET /signals`
- `GET /market/latest`
- `GET /macro/latest`
- `GET /events`
- `GET /portfolio-scenarios`
- `POST /portfolio-scenarios`
- `POST /internal/jobs/run/{job_name}`

## Provider Scope

- FRED for macro series
- Alpha Vantage for US and global market series
- KIS Open API for Korean ETF and stock quotes
- Open DART for Korean issuer reference data
- NewsAPI for geopolitical and macro event ingestion

## Current Status

- FastAPI dashboard aggregation endpoints implemented
- Korean and US asset seed universe expanded with provider mappings
- KIS and Open DART adapters added with normalization tests
- React Router dashboard added with overview, assets, events, signals, and scenario routes
- Docker Compose stack added for frontend, backend, and Postgres
