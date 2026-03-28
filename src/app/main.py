import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.assets import router as assets_router
from app.api.dashboard import router as dashboard_router
from app.api.events import router as events_router
from app.api.internal_jobs import router as internal_jobs_router
from app.api.macro import router as macro_router
from app.api.market import router as market_router
from app.api.portfolio_scenarios import router as portfolio_scenarios_router
from app.api.signals import router as signals_router
from app.api.stream import router as stream_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.scheduler import build_scheduler
from app.db.session import get_session_factory, init_db
from app.services.bootstrap_seed import (
    seed_asset_provider_maps,
    seed_assets,
    seed_signal_rules,
)
from app.services.ingestion.market import DEFAULT_KR_MARKET_SYMBOLS
from app.services.kr_realtime import KrRealtimeService, NullKrRealtimeService


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    settings = get_settings()
    init_db()
    db = get_session_factory()()
    try:
        seed_assets(db)
        seed_asset_provider_maps(db)
        seed_signal_rules(db)
    finally:
        db.close()
    scheduler = build_scheduler()
    scheduler.start()
    app.state.scheduler = scheduler
    kr_realtime = NullKrRealtimeService()
    should_start_realtime = (
        settings.kis_app_key
        and settings.kis_app_secret
        and os.getenv("PYTEST_CURRENT_TEST") is None
    )
    if should_start_realtime:
        kr_realtime = KrRealtimeService(settings=settings, symbols=DEFAULT_KR_MARKET_SYMBOLS)
    app.state.kr_realtime = kr_realtime
    await kr_realtime.start()
    try:
        yield
    finally:
        await kr_realtime.stop()
        scheduler.shutdown(wait=False)


app = FastAPI(title="MoneyMonitor", lifespan=lifespan)
app.include_router(assets_router)
app.include_router(dashboard_router)
app.include_router(market_router)
app.include_router(macro_router)
app.include_router(events_router)
app.include_router(signals_router)
app.include_router(portfolio_scenarios_router)
app.include_router(internal_jobs_router)
app.include_router(stream_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
