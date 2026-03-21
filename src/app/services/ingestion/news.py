from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.integrations.newsapi.client import NewsApiClient
from app.integrations.newsapi.normalizer import normalize_articles

DEFAULT_NEWS_QUERIES = [
    "CPI OR inflation OR FOMC",
    "\"Middle East\" AND (oil OR conflict)",
    "tariffs OR sanctions OR China slowdown",
]


def fetch_news_events(
    queries: Optional[List[str]] = None,
    client: Optional[NewsApiClient] = None,
) -> List[Dict[str, Any]]:
    settings = get_settings()
    active_client = client or NewsApiClient(api_key=settings.newsapi_api_key)
    normalized: List[Dict[str, Any]] = []

    for query in queries or DEFAULT_NEWS_QUERIES:
        payload = active_client.search(query)
        normalized.extend(normalize_articles(payload))

    return dedupe_events(normalized)


def dedupe_events(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    deduped = []
    for event in events:
        key = (event.get("source"), event.get("original_url"), event.get("title"))
        if key in seen:
            continue
        seen.add(key)
        deduped.append(event)
    return deduped
