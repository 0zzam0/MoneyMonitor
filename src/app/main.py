from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.assets import router as assets_router
from app.api.events import router as events_router
from app.api.internal_jobs import router as internal_jobs_router
from app.api.macro import router as macro_router
from app.api.market import router as market_router
from app.api.portfolio_scenarios import router as portfolio_scenarios_router
from app.api.signals import router as signals_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import get_session_factory, init_db
from app.services.bootstrap_seed import seed_assets, seed_signal_rules


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    get_settings()
    init_db()
    db = get_session_factory()()
    try:
        seed_assets(db)
        seed_signal_rules(db)
    finally:
        db.close()
    yield


app = FastAPI(title="MoneyMonitor", lifespan=lifespan)
app.include_router(assets_router)
app.include_router(market_router)
app.include_router(macro_router)
app.include_router(events_router)
app.include_router(signals_router)
app.include_router(portfolio_scenarios_router)
app.include_router(internal_jobs_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
