from fastapi.testclient import TestClient

from app.main import app


def test_assets_endpoint_returns_seeded_assets() -> None:
    client = TestClient(app)

    response = client.get("/assets")

    assert response.status_code == 200
    body = response.json()
    assert body[0]["ticker"] == "USDKRW"
