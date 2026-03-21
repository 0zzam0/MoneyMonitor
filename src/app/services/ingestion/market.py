from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.integrations.alpha_vantage.client import AlphaVantageClient
from app.integrations.alpha_vantage.normalizer import normalize_daily_adjusted_series

DEFAULT_MARKET_SYMBOLS = ["SPY", "QQQ", "GLD", "UUP", "USO", "VIXY"]


def fetch_market_series(
    symbols: Optional[List[str]] = None,
    client: Optional[AlphaVantageClient] = None,
) -> List[Dict[str, Any]]:
    settings = get_settings()
    active_client = client or AlphaVantageClient(api_key=settings.alpha_vantage_api_key)
    normalized: List[Dict[str, Any]] = []

    for symbol in symbols or DEFAULT_MARKET_SYMBOLS:
        payload = active_client.fetch_daily_adjusted(symbol)
        normalized.extend(normalize_daily_adjusted_series(symbol, payload))

    return normalized
