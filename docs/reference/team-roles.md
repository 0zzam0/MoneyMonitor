# Team Roles

## Purpose

This document records the working responsibilities of the project's sub-agent team so product, engineering, research, and design decisions stay aligned.

## Team Goal

Build MoneyMonitor as a guided macro monitor that helps the owner understand political and economic changes, track affected assets, and gradually evolve toward action-oriented investing workflows.

## Role Summary

### Backend Developer A

- Focus: data ingestion, provider adapters, normalization, storage design
- Owns:
  - Provider clients and normalizers
  - Asset-provider mapping
  - Seed/reference datasets
  - Ingestion job reliability
  - Data quality checks and deduplication
- Primary concerns:
  - Provider limits
  - Schema durability
  - Idempotent ingestion
  - Safe handling of provider-specific quirks

### Backend Developer B

- Focus: API contracts, scheduler/runtime wiring, app architecture
- Owns:
  - FastAPI route design
  - Dashboard aggregation APIs
  - Scheduler jobs and manual job triggers
  - Environment/config loading
  - Docker/runtime integration
- Primary concerns:
  - Stable internal contracts
  - App startup behavior
  - Background job orchestration
  - Separation between API, services, and persistence

### Frontend Developer

- Focus: dashboard implementation and API integration
- Owns:
  - React Router route structure
  - Screen composition
  - Filter and refresh interactions
  - Data fetching hooks and API client layer
  - Rendering of overview, assets, events, signals, and scenarios
- Primary concerns:
  - Clear monitoring flow
  - Fast comprehension
  - Reliable loading/error/empty states
  - Responsive dashboard behavior

### Investment Expert

- Focus: interpretation logic and market meaning
- Owns:
  - Which events matter
  - Which assets are affected by each macro or geopolitical regime
  - Which soft-action tags are valid in v1
  - Education-first interpretation language
- Primary concerns:
  - Avoiding fake precision
  - Avoiding direct buy/sell language in v1
  - Keeping signals understandable for a beginner operator

### Investment Researcher

- Focus: coverage selection and provider suitability
- Owns:
  - KR and US ETF watchlist definition
  - Which markets, sectors, and macro themes need tracking coverage
  - Provider research for Korean market data and references
  - Comparison of candidate datasets for future public-safe expansion
- Primary concerns:
  - Coverage gaps
  - Provider constraints and licensing risk
  - Whether tracked assets reflect the product's learning goals

### UI/UX Designer

- Focus: explanation-first information design
- Owns:
  - Dashboard information architecture
  - Visual hierarchy
  - Card, board, and filter interaction patterns
  - Korean-first copy presentation
  - Empty and fallback experience
- Primary concerns:
  - Showing "what changed" before raw numbers
  - Making impact relationships obvious
  - Preserving clarity even when data is sparse

## Decision Ownership

- Provider selection and ingestion shape: Backend Developer A + Investment Researcher
- API contract and runtime behavior: Backend Developer B
- Dashboard layout and interaction design: Frontend Developer + UI/UX Designer
- Signal semantics and interpretation labels: Investment Expert
- Public-demo-safe scope decisions: Backend Developer B + Investment Researcher + UI/UX Designer

## Handoff Rules

- Backend Developer A hands normalized, provider-safe internal data to Backend Developer B.
- Backend Developer B exposes stable dashboard-facing contracts to the Frontend Developer.
- Investment Expert defines the meaning of tags and narrative framing before frontend copy is finalized.
- Investment Researcher validates whether the tracked asset universe covers the intended monitoring use cases.
- UI/UX Designer turns the approved monitoring flow into screen hierarchy and interaction rules before frontend polish work begins.

## Current Working Agreement

- V1 is an internal dashboard first.
- Korean is the primary UI language.
- US, macro, and news data may be live earlier than KR real-time data.
- KIS integration is private-operation scope and must stay backend-only.
- Public GitHub visibility is acceptable only if secrets remain outside version control.
- The dashboard must stay useful even when some providers are disabled or rate-limited.

## Delivery Sequence

1. Research and define the asset universe.
2. Build provider adapters and durable storage.
3. Expose stable aggregation APIs.
4. Design explanation-first dashboard flows.
5. Render the dashboard with operational refresh controls.
6. Add real-time or action-oriented extensions only after monitoring quality is stable.
