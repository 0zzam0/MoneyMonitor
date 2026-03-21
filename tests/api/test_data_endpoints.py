from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.bootstrap_seed import seed_assets
from app.services.event_data import store_event_records
from app.services.macro_data import store_macro_records
from app.services.market_data import store_market_records
from app.services.signal_data import refresh_signals


def _db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)
    session = testing_session()
    seed_assets(session)
    store_market_records(
        session,
        [
            {
                "ticker": "SPY",
                "observed_at": "2026-03-20T00:00:00",
                "open": 524.1,
                "high": 529.0,
                "low": 523.5,
                "close": 528.55,
                "adjusted_close": 528.55,
                "volume": 100.0,
                "change_percent": 0.85,
                "source": "alpha_vantage",
            }
        ],
    )
    store_macro_records(
        session,
        [
            {
                "series_code": "CPIAUCSL",
                "name": "US CPI",
                "region": "US",
                "observed_at": "2026-01-01",
                "value": 318.45,
                "unit": "index",
                "frequency": "monthly",
                "source": "fred",
            },
            {
                "series_code": "CPIAUCSL",
                "name": "US CPI",
                "region": "US",
                "observed_at": "2025-12-01",
                "value": 317.20,
                "unit": "index",
                "frequency": "monthly",
                "source": "fred",
            },
        ],
    )
    store_event_records(
        session,
        [
            {
                "external_id": "e1",
                "title": "Middle East conflict raises oil supply fears",
                "summary": "desc",
                "occurred_at": "2026-03-20T08:30:00Z",
                "country": None,
                "region": "MiddleEast",
                "category": "energy",
                "severity": 0.9,
                "source": "newsapi",
                "original_url": "https://example.com/1",
                "raw_text": "desc",
                "tags": ["oil", "conflict"],
            }
        ],
    )
    refresh_signals(session)
    return session


def test_market_macro_events_and_signals_are_db_backed() -> None:
    db = _db()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    market = client.get("/market/latest")
    macro = client.get("/macro/latest")
    events = client.get("/events")
    signals = client.get("/signals")

    assert market.status_code == 200
    assert macro.status_code == 200
    assert events.status_code == 200
    assert signals.status_code == 200
    assert market.json()[0]["ticker"] == "SPY"
    assert macro.json()[0]["series_code"] == "CPIAUCSL"
    assert events.json()[0]["region"] == "MiddleEast"
    assert len(signals.json()) > 0
    app.dependency_overrides.clear()
    db.close()
