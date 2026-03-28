from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.bootstrap_seed import seed_assets


def test_assets_endpoint_returns_seeded_assets() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)
    db = testing_session()
    seed_assets(db)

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
