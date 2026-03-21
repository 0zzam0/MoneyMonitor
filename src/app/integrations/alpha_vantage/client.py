from typing import Any, Dict, Optional

import httpx


class AlphaVantageClient:
    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self, api_key: Optional[str], timeout: float = 10.0) -> None:
        self.api_key = api_key
        self.timeout = timeout

    def fetch_daily_adjusted(self, symbol: str) -> Dict[str, Any]:
        response = httpx.get(
            self.BASE_URL,
            params={
                "apikey": self.api_key,
                "function": "TIME_SERIES_DAILY_ADJUSTED",
                "symbol": symbol,
                "outputsize": "compact",
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()
