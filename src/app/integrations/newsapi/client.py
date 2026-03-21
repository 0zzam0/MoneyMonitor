from typing import Any, Dict, Optional

import httpx


class NewsApiClient:
    BASE_URL = "https://newsapi.org/v2/everything"

    def __init__(self, api_key: Optional[str], timeout: float = 10.0) -> None:
        self.api_key = api_key
        self.timeout = timeout

    def search(self, query: str, language: str = "en", page_size: int = 20) -> Dict[str, Any]:
        response = httpx.get(
            self.BASE_URL,
            params={
                "q": query,
                "language": language,
                "pageSize": page_size,
                "apiKey": self.api_key,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()
