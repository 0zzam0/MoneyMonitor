from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.bootstrap_seed import seed_assets
from app.services.event_data import store_event_records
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


def test_signals_endpoint_returns_list() -> None:
    db = _db()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    response = client.get("/signals")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    app.dependency_overrides.clear()
    db.close()


def test_portfolio_scenario_requires_full_weight() -> None:
    client = TestClient(app)

    response = client.post(
        "/portfolio-scenarios",
        json={
            "name": "defensive",
            "description": "test",
            "items": [
                {"ticker": "GOLD", "weight": 0.6},
                {"ticker": "DXY", "weight": 0.3},
            ],
        },
    )

    assert response.status_code == 400
