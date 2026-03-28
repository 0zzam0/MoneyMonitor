from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import get_engine, get_session_factory
from app.main import app


def test_app_lifespan_starts_and_stops_scheduler(
    monkeypatch, tmp_path: Path
) -> None:
    database_url = f"sqlite:///{tmp_path / 'scheduler.db'}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("DEBUG", "false")
    get_settings.cache_clear()
    get_engine.cache_clear()
    get_session_factory.cache_clear()

    try:
        with TestClient(app):
            assert app.state.scheduler.running is True

        assert app.state.scheduler.running is False
    finally:
        get_session_factory.cache_clear()
        get_engine.cache_clear()
        get_settings.cache_clear()
