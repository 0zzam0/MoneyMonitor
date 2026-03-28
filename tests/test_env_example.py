from pathlib import Path


def test_env_example_exists() -> None:
    assert Path(".env.example").exists()


def test_env_example_uses_local_socket_database_url() -> None:
    env_example = Path(".env.example").read_text(encoding="utf-8")

    assert "DATABASE_URL=postgresql+psycopg:///moneymonitor" in env_example


def test_env_example_lists_korean_market_provider_variables() -> None:
    env_example = Path(".env.example").read_text(encoding="utf-8")

    assert "KIS_APP_KEY=replace-me" in env_example
    assert "KIS_APP_SECRET=replace-me" in env_example
    assert "KIS_WS_URL=ws://ops.koreainvestment.com:31000" in env_example
    assert "OPENDART_API_KEY=replace-me" in env_example
