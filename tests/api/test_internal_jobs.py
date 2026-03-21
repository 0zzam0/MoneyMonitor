from fastapi.testclient import TestClient

from app.main import app


def test_manual_job_trigger_rejects_unknown_job() -> None:
    client = TestClient(app)

    response = client.post("/internal/jobs/run/does-not-exist")

    assert response.status_code == 404
