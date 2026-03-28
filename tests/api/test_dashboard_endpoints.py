from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.bootstrap_seed import seed_asset_provider_maps, seed_assets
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
    return session


def test_dashboard_overview_endpoint_returns_guided_monitor_payload() -> None:
    db = _db()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    response = client.get("/dashboard/overview")

    assert response.status_code == 200
    body = response.json()
    assert "headline_cards" in body
    assert "interpretation_tags" in body
    assert body["market_board"]["KR"][0]["country"] == "KR"
    assert body["realtime_status"]["key"] in {
        "disabled",
        "connecting",
        "live",
        "after_hours",
        "weekend",
        "stale",
    }
    app.dependency_overrides.clear()
    db.close()


def test_dashboard_assets_endpoint_filters_by_country_theme_and_tag() -> None:
    db = _db()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    response = client.get("/dashboard/assets", params={"country": "KR", "theme": "us_index"})

    assert response.status_code == 200
    body = response.json()
    assert any(asset["ticker"] == "360750" for asset in body)
    assert all(asset["country"] == "KR" for asset in body)
    assert all(asset["theme"] == "us_index" for asset in body)
    app.dependency_overrides.clear()
    db.close()


class _StubKrRealtimeService:
    def __init__(self) -> None:
        self._snapshot = {
            "360750": {
                "ticker": "360750",
                "close": 15910.0,
                "change_percent": 2.1,
                "observed_at": "2026-03-22T09:30:01+09:00",
            }
        }
        self._status = {
            "key": "weekend",
            "label": "주말 대기",
            "message": "주말이라 KR 실시간 체결이 들어오지 않습니다.",
            "configured": True,
            "connected": True,
            "market_phase": "weekend",
            "stale": False,
            "last_quote_at": "2026-03-22T09:30:01+09:00",
        }

    def snapshot(self) -> dict:
        return self._snapshot

    def status(self) -> dict:
        return self._status

    async def stream(self, request):
        del request
        yield (
            'event: snapshot\n'
            'data: {"quotes":[{"ticker":"360750","close":15910.0,"change_percent":2.1,'
            '"observed_at":"2026-03-22T09:30:01+09:00"}],"status":{"key":"weekend",'
            '"label":"주말 대기","message":"주말이라 KR 실시간 체결이 들어오지 않습니다.",'
            '"configured":true,"connected":true,"market_phase":"weekend","stale":false,'
            '"last_quote_at":"2026-03-22T09:30:01+09:00"}}\n\n'
        )


def test_dashboard_assets_endpoint_prefers_live_quote_snapshot() -> None:
    db = _db()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    app.state.kr_realtime = _StubKrRealtimeService()
    client = TestClient(app)

    response = client.get("/dashboard/assets", params={"country": "KR", "theme": "us_index"})

    assert response.status_code == 200
    body = response.json()
    asset = next(item for item in body if item["ticker"] == "360750")
    assert asset["close"] == 15910.0
    app.dependency_overrides.clear()
    db.close()


def test_kr_market_stream_endpoint_emits_snapshot_event() -> None:
    app.state.kr_realtime = _StubKrRealtimeService()
    client = TestClient(app)

    with client.stream("GET", "/stream/market/kr") as response:
        chunk = next(response.iter_text())

    assert response.status_code == 200
    assert "event: snapshot" in chunk
    assert '"ticker":"360750"' in chunk
    assert '"status":{"key":"weekend"' in chunk
