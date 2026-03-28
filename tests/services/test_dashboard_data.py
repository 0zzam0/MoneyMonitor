from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.services.bootstrap_seed import seed_asset_provider_maps, seed_assets
from app.services.dashboard_data import get_dashboard_overview, list_dashboard_assets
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
    seed_asset_provider_maps(session)
    return session


def test_store_market_records_uses_provider_mappings_for_kr_and_us_assets() -> None:
    session = _db()
    stored = store_market_records(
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
            },
            {
                "ticker": "360750",
                "observed_at": "2026-03-20T00:00:00",
                "open": 15580.0,
                "high": 15840.0,
                "low": 15550.0,
                "close": 15780.0,
                "adjusted_close": 15780.0,
                "volume": 120034.0,
                "change_percent": 1.28,
                "source": "kis",
            },
        ],
    )

    rows = list_dashboard_assets(session)

    assert stored == 2
    tickers = {row["ticker"] for row in rows if row["close"] is not None}
    assert {"SPY", "360750"} <= tickers
    session.close()


def test_dashboard_overview_returns_narratives_tags_and_market_board() -> None:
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
            },
            {
                "ticker": "360750",
                "observed_at": "2026-03-20T00:00:00",
                "open": 15580.0,
                "high": 15840.0,
                "low": 15550.0,
                "close": 15780.0,
                "adjusted_close": 15780.0,
                "volume": 120034.0,
                "change_percent": 1.28,
                "source": "kis",
            },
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
    overview = get_dashboard_overview(
        session,
        realtime_status={
            "key": "weekend",
            "label": "주말 대기",
            "message": "주말이라 KR 실시간 체결이 들어오지 않습니다.",
            "configured": True,
            "connected": True,
            "market_phase": "weekend",
            "stale": False,
            "last_quote_at": None,
        },
    )

    assert overview["headline_cards"][0]["why_it_matters"]
    assert any(tag["key"] == "risk_off" for tag in overview["interpretation_tags"])
    assert "KR" in overview["market_board"]
    assert "US" in overview["market_board"]
    assert any(asset["ticker"] == "360750" for asset in overview["market_board"]["KR"])
    assert overview["realtime_status"]["key"] == "weekend"
    session.close()


def test_dashboard_assets_overlay_live_quotes_without_persisting() -> None:
    session = _db()
    store_market_records(
        session,
        [
            {
                "ticker": "360750",
                "observed_at": "2026-03-20T00:00:00",
                "open": 15580.0,
                "high": 15840.0,
                "low": 15550.0,
                "close": 15780.0,
                "adjusted_close": 15780.0,
                "volume": 120034.0,
                "change_percent": 1.28,
                "source": "kis",
            },
        ],
    )

    rows = list_dashboard_assets(
        session,
        country="KR",
        live_quotes={
            "360750": {
                "ticker": "360750",
                "close": 15910.0,
                "change_percent": 2.1,
                "observed_at": "2026-03-22T09:30:01+09:00",
            }
        },
    )

    row = next(asset for asset in rows if asset["ticker"] == "360750")

    assert row["close"] == 15910.0
    assert row["change_percent"] == 2.1
    assert row["observed_at"] == "2026-03-22T09:30:01+09:00"
    session.close()
