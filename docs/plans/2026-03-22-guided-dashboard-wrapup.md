# Guided Dashboard Wrap-Up

**Date:** 2026-03-22  
**Status:** Section 2 and Section 3 implemented  
**Audience:** Owner/operator, future contributors, sub-agent handoff

## Product Direction Confirmed

MoneyMonitor v1 is now positioned as a Korean-language guided macro monitor for internal use first. The immediate product goal remains:

- understand what is changing in markets and politics
- see which KR/US assets are affected
- stay extensible toward later action-oriented investing workflows

Direct buy/sell recommendations remain out of scope for v1. Interpretation stays education-first and rule-based.

## Section 2 Outcome

Section 2 design decisions are now reflected in the codebase:

- frontend stack: `React Router v7 + Vite + TypeScript`
- backend stack: existing `FastAPI + SQLAlchemy + PostgreSQL`
- runtime shape: `Docker Compose` with `frontend`, `backend`, `db`
- provider strategy:
  - US/global market: `Alpha Vantage`
  - macro: `FRED`
  - events: `NewsAPI`
  - KR market: `KIS Open API`
  - KR reference data: `Open DART`

### Data and Domain Changes

- Added `asset_provider_maps` so one tracked asset can map cleanly to different provider symbols.
- Expanded asset metadata with monitoring-facing fields such as `country`, `theme`, `vehicle`, `sensitivity_tags`, and `learning_label`.
- Seeded a broader KR/US watchlist covering broad market, US-index-tracking KR ETFs, tech, dividend, bond/hedge, gold, USD, oil, and volatility-adjacent assets.

### API and Dashboard Changes

- Added dashboard-facing aggregate endpoints:
  - `GET /dashboard/overview`
  - `GET /dashboard/assets`
- Preserved lower-level operational/debug endpoints for `market`, `macro`, `events`, `signals`, and manual job triggers.
- Added a React Router dashboard with:
  - `Overview`
  - `Assets`
  - `Events`
  - `Signals`
  - `Portfolio Scenarios`

## Section 3 Outcome

The KR real-time path is implemented with this delivery model:

`KIS websocket -> FastAPI backend -> SSE -> frontend`

### Why This Shape Won

- KIS secrets stay backend-only.
- Frontend receives live KR updates without directly touching KIS.
- The overview and asset screens can render initial REST state and then apply live patches incrementally.
- The path stays compatible with a future public/demo mode where KR real-time can be disabled without breaking the dashboard.

### Runtime Flow

1. Backend issues KIS `access_token` through `POST /oauth2/tokenP`
2. Backend issues KIS websocket `approval_key` through `POST /oauth2/Approval`
3. Backend opens the KIS mock websocket and subscribes to the curated KR symbols
4. Incoming trade frames are normalized into internal quote records
5. Latest KR quotes are cached in memory
6. Backend exposes them through `GET /stream/market/kr` as SSE events
7. Frontend patches KR cards/tables from the stream after initial REST render

### Current Limitation

- Today is **2026-03-22 (Sunday, KST)**, so live KR trade ticks may not appear until market hours even when the websocket is connected successfully.
- Current live quote state is in-memory only. It updates API overlays and the UI, but it is not yet persisted as a durable intraday stream.

## Sub-Agent Agreements Recorded

### Backend Developer A

- Keep provider logic isolated and normalize all KR realtime frames before they touch dashboard code.
- Treat KIS as a private-operation provider only.

### Backend Developer B

- Own the backend runtime path for real-time delivery.
- Expose frontend-safe streaming through SSE rather than passing KIS details to the browser.

### Frontend Developer

- Keep live updates additive.
- Use REST for first paint and SSE only for patching KR prices and connection status.

### Investment Expert

- Real-time numbers are secondary to interpretation.
- The dashboard must still prioritize “what changed” and “why it matters.”

### Investment Researcher

- KR coverage should stay curated in v1 rather than trying to mirror the whole market.
- KIS is acceptable for personal operation, but future public-facing expansion needs provider optionality.

### UI/UX Designer

- Real-time status must be visible but not dominate the page.
- Sparse-data and out-of-hours states need to remain understandable.

## Verification Snapshot

Verified on 2026-03-22:

- `make lint`
  - passed
- `make test`
  - backend: `52 passed`
  - frontend: `2 passed`
- `curl http://localhost:8000/health`
  - returned `{"status":"ok"}`
- `http://localhost:5173/api/dashboard/overview`
  - returned overview data with `headline_cards`, `KR/US` market board sections, and refresh actions
- KIS mock auth and websocket smoke
  - `access_token` issued successfully
  - `approval_key` issued successfully
  - websocket subscription for `069500` returned `H0STCNT0` subscribe acknowledgement

## Follow-Up Note (2026-03-28)

A UI/state hardening pass was applied after the initial wrap-up:

- dashboard overview now exposes a clearer top summary area for KR realtime state, headline volume, interpretation tags, and affected assets
- assets screen now shows operator-facing realtime/fallback messaging and a more scannable asset layout
- backend realtime status now distinguishes states such as `disabled`, `connecting`, `live`, `after_hours`, `weekend`, and `stale`
- SSE snapshot events now carry explicit realtime status payloads rather than only loose connection booleans

This follow-up did not change the core architecture. It refined operator usability and made out-of-hours behavior easier to understand.

## Next Session Candidate Tasks

1. Improve dashboard visual design and information hierarchy now that backend and live delivery exist.
2. Persist KR intraday live quotes or derive a lightweight snapshot history if replay/debugging becomes necessary.
3. Add public-safe fallback behavior when KIS is disabled.
4. Expand explanation cards so live price moves and event interpretation feel more connected.
