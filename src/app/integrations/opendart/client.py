from typing import Any, Dict, Optional

import httpx


class OpenDartClient:
    BASE_URL = "https://opendart.fss.or.kr/api/company.json"

    def __init__(self, api_key: Optional[str], timeout: float = 10.0) -> None:
        self.api_key = api_key
        self.timeout = timeout

    def fetch_company_profile(self, corp_code: str) -> Dict[str, Any]:
        response = httpx.get(
            self.BASE_URL,
            params={"crtfc_key": self.api_key, "corp_code": corp_code},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()
