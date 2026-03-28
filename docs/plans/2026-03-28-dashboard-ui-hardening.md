# Dashboard UI Hardening Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Improve the guided dashboard so the overview and assets screens are easier to read, clearly communicate realtime/fallback state, and remain useful outside market hours.

**Architecture:** Keep the existing split of `FastAPI + SSE + React Router`, but strengthen the backend status contract and make the frontend explanation-first. Use backend-derived realtime state for truth, then let the frontend render explicit operator-facing states such as connected, after-hours, stale, and disabled.

**Tech Stack:** FastAPI, SQLAlchemy, pytest, React Router v7, Vite, TypeScript, Vitest, Testing Library

---

### Task 1: Add backend realtime status contract

**Files:**
- Modify: `src/app/services/kr_realtime.py`
- Modify: `src/app/api/stream.py`
- Modify: `src/app/api/dashboard.py`
- Modify: `src/app/schemas/dashboard.py`
- Modify: `src/app/services/dashboard_data.py`
- Test: `tests/api/test_dashboard_endpoints.py`
- Test: `tests/services/test_dashboard_data.py`

**Step 1: Write the failing tests**

Add tests asserting:

- dashboard overview includes a realtime status payload
- SSE snapshot/status events include enough fields to distinguish `connected`, `configured`, `after_hours`, and `last_quote_at`
- dashboard overview still renders correctly when KR realtime is disabled or when no live quotes exist

**Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_dashboard_endpoints.py tests/services/test_dashboard_data.py -v`
Expected: FAIL because the richer realtime status fields do not exist yet.

**Step 3: Write minimal implementation**

- Add a backend-facing status shape, for example:
  - `configured`
  - `connected`
  - `market_phase`
  - `last_quote_at`
  - `message`
- Have the realtime service compute operator-safe status values even when no tick has arrived yet.
- Include this status in:
  - dashboard overview
  - SSE snapshot/status events

**Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_dashboard_endpoints.py tests/services/test_dashboard_data.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/app/services/kr_realtime.py src/app/api/stream.py src/app/api/dashboard.py src/app/schemas/dashboard.py src/app/services/dashboard_data.py tests/api/test_dashboard_endpoints.py tests/services/test_dashboard_data.py
git commit -m "feat: add dashboard realtime status contract"
```

### Task 2: Add frontend tests for operator-facing state UX

**Files:**
- Modify: `frontend/src/__tests__/overview-page.test.tsx`
- Modify: `frontend/src/__tests__/assets-page.test.tsx`
- Create or Modify: `frontend/src/lib/types.ts`
- Create or Modify: `frontend/src/lib/kr-market-stream.ts`

**Step 1: Write the failing tests**

Add tests asserting:

- overview shows a clear KR realtime status label/message
- assets page shows disabled or after-hours messaging without looking broken
- live snapshot events patch status and price independently

**Step 2: Run test to verify it fails**

Run: `npm run test:ui -- --run frontend/src/__tests__/overview-page.test.tsx frontend/src/__tests__/assets-page.test.tsx`
Expected: FAIL because the richer UX state is not rendered yet.

**Step 3: Write minimal implementation**

- Extend the frontend types and stream helpers to accept richer realtime status data.
- Add small formatting helpers so UI text is deterministic and easy to test.

**Step 4: Run test to verify it passes**

Run: `npm run test:ui -- --run frontend/src/__tests__/overview-page.test.tsx frontend/src/__tests__/assets-page.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add frontend/src/__tests__/overview-page.test.tsx frontend/src/__tests__/assets-page.test.tsx frontend/src/lib/types.ts frontend/src/lib/kr-market-stream.ts
git commit -m "test: cover dashboard realtime status states"
```

### Task 3: Redesign the app shell and overview page

**Files:**
- Modify: `frontend/src/components/app-shell.tsx`
- Modify: `frontend/src/routes/overview-page.tsx`
- Modify: `frontend/src/styles.css`

**Step 1: Write the failing test**

Extend the overview test to assert:

- the hero or top summary exposes a clearer operational summary
- the KR realtime state is visible near the top
- the major sections still render but in a more guided hierarchy

**Step 2: Run test to verify it fails**

Run: `npm run test:ui -- --run frontend/src/__tests__/overview-page.test.tsx`
Expected: FAIL because the new structure and labels are not present yet.

**Step 3: Write minimal implementation**

- Rework the shell so the page feels more intentional and dashboard-like, not just stacked panels.
- Add a top operational summary area on the overview page.
- Keep the existing data flow, but present:
  - `오늘의 핵심 변화`
  - `시장 해석 태그`
  - `영향 자산`
  - `한미 감시판`
  - `수동 실행`
  in a clearer visual order.

**Step 4: Run test to verify it passes**

Run: `npm run test:ui -- --run frontend/src/__tests__/overview-page.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add frontend/src/components/app-shell.tsx frontend/src/routes/overview-page.tsx frontend/src/styles.css
git commit -m "feat: redesign overview dashboard layout"
```

### Task 4: Redesign the assets page for operator scanning

**Files:**
- Modify: `frontend/src/routes/assets-page.tsx`
- Modify: `frontend/src/styles.css`
- Test: `frontend/src/__tests__/assets-page.test.tsx`

**Step 1: Write the failing test**

Extend the assets page test to assert:

- the page shows a status summary and filter context
- asset rows/cards expose tags or metadata in a way that is easier to scan
- empty/fallback states remain explicit

**Step 2: Run test to verify it fails**

Run: `npm run test:ui -- --run frontend/src/__tests__/assets-page.test.tsx`
Expected: FAIL because the richer layout and status copy do not exist yet.

**Step 3: Write minimal implementation**

- Keep the current filters, but improve hierarchy and scanability.
- Distinguish KR and US context more clearly.
- Show operator-safe realtime/fallback messaging above the list.

**Step 4: Run test to verify it passes**

Run: `npm run test:ui -- --run frontend/src/__tests__/assets-page.test.tsx`
Expected: PASS

**Step 5: Commit**

```bash
git add frontend/src/routes/assets-page.tsx frontend/src/styles.css frontend/src/__tests__/assets-page.test.tsx
git commit -m "feat: improve assets scanning experience"
```

### Task 5: Final verification and documentation note

**Files:**
- Modify: `docs/plans/2026-03-22-guided-dashboard-wrapup.md`

**Step 1: Write the failing test**

No new code test. This task is verification and implementation-note only.

**Step 2: Run test to verify current behavior**

Run: `make lint`
Expected: PASS

Run: `make test`
Expected: PASS

**Step 3: Write minimal implementation**

- Add a short note to the wrap-up document summarizing the 2026-03-28 UI/state hardening pass and any remaining gaps.

**Step 4: Run test to verify it passes**

Run: `make lint && make test`
Expected: PASS

**Step 5: Commit**

```bash
git add docs/plans/2026-03-22-guided-dashboard-wrapup.md
git commit -m "docs: note dashboard ui hardening pass"
```
