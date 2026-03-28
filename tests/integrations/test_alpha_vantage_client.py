from typing import Any

from app.integrations.alpha_vantage.client import AlphaVantageClient


class _DummyResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, Any]:
        return {"Time Series (Daily)": {}}


def test_fetch_daily_adjusted_uses_free_daily_endpoint(monkeypatch) -> None:
    captured: dict[str, Any] = {}

    def fake_get(url: str, params: dict[str, Any], timeout: float) -> _DummyResponse:
        captured["url"] = url
        captured["params"] = params
        captured["timeout"] = timeout
        return _DummyResponse()

    monkeypatch.setattr("app.integrations.alpha_vantage.client.httpx.get", fake_get)

    client = AlphaVantageClient(api_key="demo", timeout=3.0)
    client.fetch_daily_adjusted("SPY")

    assert captured["params"]["function"] == "TIME_SERIES_DAILY"
