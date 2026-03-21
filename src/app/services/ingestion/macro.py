from typing import Any, Dict, List, Optional

from app.core.config import get_settings
from app.integrations.fred.client import FredClient
from app.integrations.fred.normalizer import normalize_fred_observations

DEFAULT_FRED_SERIES = ["CPIAUCSL", "UNRATE", "FEDFUNDS", "DGS2", "DGS10"]


def fetch_macro_series(
    series_codes: Optional[List[str]] = None,
    client: Optional[FredClient] = None,
) -> List[Dict[str, Any]]:
    settings = get_settings()
    active_client = client or FredClient(api_key=settings.fred_api_key)
    normalized: List[Dict[str, Any]] = []

    for series_code in series_codes or DEFAULT_FRED_SERIES:
        payload = active_client.fetch_series_observations(series_code)
        normalized.extend(normalize_fred_observations(series_code, payload))

    return normalized
