from fastapi.testclient import TestClient

from app.main import app


def test_manual_job_trigger_rejects_unknown_job() -> None:
    client = TestClient(app)

    response = client.post("/internal/jobs/run/does-not-exist")

    assert response.status_code == 404


def test_manual_job_trigger_runs_known_job(monkeypatch) -> None:
    monkeypatch.setitem(
        __import__("app.core.scheduler", fromlist=["JOB_REGISTRY"]).JOB_REGISTRY,
        "refresh_signals",
        lambda: {"status": "accepted", "records": 0},
    )
    client = TestClient(app)

    response = client.post("/internal/jobs/run/refresh_signals")

    assert response.status_code == 200
    assert response.json()["status"] == "accepted"
