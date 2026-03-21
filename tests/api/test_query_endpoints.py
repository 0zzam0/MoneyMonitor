from fastapi.testclient import TestClient

from app.main import app


def test_signals_endpoint_returns_list() -> None:
    client = TestClient(app)

    response = client.get("/signals")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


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
