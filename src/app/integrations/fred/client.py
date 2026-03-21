from typing import Any, Dict, Optional

import httpx


class FredClient:
    BASE_URL = "https://api.stlouisfed.org/fred"

    def __init__(self, api_key: Optional[str], timeout: float = 10.0) -> None:
        self.api_key = api_key
        self.timeout = timeout

    def fetch_series_observations(self, series_id: str) -> Dict[str, Any]:
        response = httpx.get(
            f"{self.BASE_URL}/series/observations",
            params={
                "api_key": self.api_key,
                "file_type": "json",
                "series_id": series_id,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()
