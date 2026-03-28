from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.integrations.alpha_vantage.client import AlphaVantageClient
from app.integrations.alpha_vantage.normalizer import normalize_daily_adjusted_series
from app.integrations.kis.client import KisDomesticClient
from app.integrations.kis.normalizer import normalize_domestic_quote

DEFAULT_MARKET_SYMBOLS = ["SPY", "QQQ", "GLD", "UUP", "USO", "VIXY"]
DEFAULT_KR_MARKET_SYMBOLS = ["069500", "360750", "133690", "132030", "261240"]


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


def fetch_kr_market_series(
    symbols: Optional[List[str]] = None,
    client: Optional[KisDomesticClient] = None,
) -> List[Dict[str, Any]]:
    settings = get_settings()
    active_client = client or KisDomesticClient(
        app_key=settings.kis_app_key,
        app_secret=settings.kis_app_secret,
        access_token=settings.kis_access_token,
        base_url=settings.kis_base_url,
    )
    normalized: List[Dict[str, Any]] = []

    for symbol in symbols or DEFAULT_KR_MARKET_SYMBOLS:
        payload = active_client.fetch_domestic_quote(symbol)
        normalized.append(normalize_domestic_quote(symbol, payload))

    return normalized
