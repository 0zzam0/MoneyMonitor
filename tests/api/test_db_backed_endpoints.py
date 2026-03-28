from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.bootstrap_seed import seed_assets


def _build_test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_assets(db)
    return db


def test_assets_endpoint_reads_from_database() -> None:
    db = _build_test_db()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    response = client.get("/assets")

    assert response.status_code == 200
    tickers = {row["ticker"] for row in response.json()}
    assert {"DXY", "SPY", "360750"} <= tickers
    app.dependency_overrides.clear()
    db.close()


def test_portfolio_scenario_persists_in_database() -> None:
    db = _build_test_db()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    create_response = client.post(
        "/portfolio-scenarios",
        json={
            "name": "defensive",
            "description": "db-backed",
            "items": [
                {"ticker": "DXY", "weight": 0.4},
                {"ticker": "GOLD", "weight": 0.6},
            ],
        },
    )
    list_response = client.get("/portfolio-scenarios")

    assert create_response.status_code == 200
    assert list_response.status_code == 200
    assert list_response.json()[0]["name"] == "defensive"
    app.dependency_overrides.clear()
    db.close()
