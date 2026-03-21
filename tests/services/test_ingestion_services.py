from typing import Any, Dict

from app.services.ingestion.macro import fetch_macro_series
from app.services.ingestion.market import fetch_market_series
from app.services.ingestion.news import dedupe_events, fetch_news_events


class StubFredClient:
    def __init__(self, payload: Dict[str, Any]) -> None:
        self.payload = payload

    def fetch_series_observations(self, series_id: str) -> Dict[str, Any]:
        return self.payload


class StubAlphaVantageClient:
    def __init__(self, payload: Dict[str, Any]) -> None:
        self.payload = payload

    def fetch_daily_adjusted(self, symbol: str) -> Dict[str, Any]:
        return self.payload


class StubNewsApiClient:
    def __init__(self, payload: Dict[str, Any]) -> None:
        self.payload = payload

    def search(self, query: str) -> Dict[str, Any]:
        return self.payload


def test_fetch_macro_series_uses_normalizer(fred_payload) -> None:
    records = fetch_macro_series(["CPIAUCSL"], client=StubFredClient(fred_payload))

    assert records[0]["series_code"] == "CPIAUCSL"
    assert len(records) == 2


def test_fetch_market_series_uses_normalizer(alpha_vantage_payload) -> None:
    records = fetch_market_series(["SPY"], client=StubAlphaVantageClient(alpha_vantage_payload))

    assert records[0]["ticker"] == "SPY"
    assert len(records) == 2


def test_fetch_news_events_dedupes_articles(newsapi_payload) -> None:
    records = fetch_news_events(
        ["oil"],
        client=StubNewsApiClient(
            {
                "articles": newsapi_payload["articles"] + [newsapi_payload["articles"][0]],
            }
        ),
    )

    assert len(records) == 2


def test_dedupe_events_filters_duplicate_urls() -> None:
    records = dedupe_events(
        [
            {"source": "newsapi", "original_url": "a", "title": "x"},
            {"source": "newsapi", "original_url": "a", "title": "x"},
            {"source": "newsapi", "original_url": "b", "title": "y"},
        ]
    )

    assert len(records) == 2
