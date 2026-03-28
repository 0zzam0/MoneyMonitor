from pathlib import Path

from app.core.config import Settings


def test_settings_treat_unknown_debug_strings_as_false(
    monkeypatch, tmp_path: Path
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("DEBUG=false\n", encoding="utf-8")
    monkeypatch.setenv("DEBUG", "release")

    settings = Settings(_env_file=env_file)

    assert settings.debug is False


def test_settings_default_database_url_targets_local_createdb(monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    settings = Settings(_env_file=None)

    assert settings.database_url == "postgresql+psycopg:///moneymonitor"


def test_settings_default_kis_mock_urls(monkeypatch) -> None:
    monkeypatch.delenv("KIS_BASE_URL", raising=False)
    monkeypatch.delenv("KIS_WS_URL", raising=False)

    settings = Settings(_env_file=None)

    assert settings.kis_base_url == "https://openapivts.koreainvestment.com:29443"
    assert settings.kis_ws_url == "ws://ops.koreainvestment.com:31000"
