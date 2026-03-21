from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.services.bootstrap_seed import seed_assets
from app.services.event_data import list_recent_events, store_event_records
from app.services.macro_data import list_latest_macro, store_macro_records
from app.services.market_data import list_latest_market, store_market_records
from app.services.signal_data import list_recent_signals, refresh_signals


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
    return session


def test_store_and_list_market_records() -> None:
    session = _db()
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

    rows = list_latest_market(session)

    assert rows[0]["ticker"] == "SPY"
    session.close()


def test_store_and_list_macro_records() -> None:
    session = _db()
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
                "value": 317.2,
                "unit": "index",
                "frequency": "monthly",
                "source": "fred",
            },
        ],
    )

    rows = list_latest_macro(session)

    assert rows[0]["series_code"] == "CPIAUCSL"
    assert rows[0]["previous_value"] == 317.2
    session.close()


def test_store_events_and_refresh_signals() -> None:
    session = _db()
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
    store_macro_records(
        session,
        [
            {
                "series_code": "UNRATE",
                "name": "US Unemployment Rate",
                "region": "US",
                "observed_at": "2026-02-01",
                "value": 4.5,
                "unit": "percent",
                "frequency": "monthly",
                "source": "fred",
            },
            {
                "series_code": "UNRATE",
                "name": "US Unemployment Rate",
                "region": "US",
                "observed_at": "2026-01-01",
                "value": 4.2,
                "unit": "percent",
                "frequency": "monthly",
                "source": "fred",
            },
        ],
    )

    refresh_signals(session)

    events = list_recent_events(session)
    signals = list_recent_signals(session)

    assert events[0]["title"] == "Middle East conflict raises oil supply fears"
    assert any(signal["signal_type"] == "oil_shock" for signal in signals)
    assert any(signal["signal_type"] == "growth_slowdown" for signal in signals)
    session.close()
