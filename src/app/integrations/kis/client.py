from typing import Any, Dict, Optional

import httpx


class KisDomesticClient:
    BASE_URL = "https://openapi.koreainvestment.com:9443"

    def __init__(
        self,
        app_key: Optional[str],
        app_secret: Optional[str],
        access_token: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 10.0,
    ) -> None:
        self.app_key = app_key
        self.app_secret = app_secret
        self.access_token = access_token
        self.base_url = base_url or self.BASE_URL
        self.timeout = timeout

    def issue_access_token(self) -> str:
        self._validate_credentials()
        response = httpx.post(
            f"{self.base_url}/oauth2/tokenP",
            json={
                "grant_type": "client_credentials",
                "appkey": self.app_key,
                "appsecret": self.app_secret,
            },
            headers={"content-type": "application/json"},
            timeout=self.timeout,
        )
        response.raise_for_status()
        token = response.json()["access_token"]
        self.access_token = token
        return token

    def issue_approval_key(self) -> str:
        self._validate_credentials()
        response = httpx.post(
            f"{self.base_url}/oauth2/Approval",
            json={
                "grant_type": "client_credentials",
                "appkey": self.app_key,
                "secretkey": self.app_secret,
            },
            headers={"content-type": "application/json"},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()["approval_key"]

    def fetch_domestic_quote(self, symbol: str) -> Dict[str, Any]:
        access_token = self.access_token or self.issue_access_token()
        headers = {
            "appkey": self.app_key or "",
            "appsecret": self.app_secret or "",
            "tr_id": "FHKST01010100",
            "authorization": f"Bearer {access_token}",
        }

        response = httpx.get(
            f"{self.base_url}/uapi/domestic-stock/v1/quotations/inquire-price",
            headers=headers,
            params={"fid_cond_mrkt_div_code": "J", "fid_input_iscd": symbol},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def _validate_credentials(self) -> None:
        if not self.app_key or not self.app_secret:
            raise ValueError("KIS app_key and app_secret are required")
