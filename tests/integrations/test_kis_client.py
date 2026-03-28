import httpx

from app.integrations.kis.client import KisDomesticClient


def _response(url: str, payload: dict) -> httpx.Response:
    request = httpx.Request("POST", url)
    return httpx.Response(200, json=payload, request=request)


def test_kis_client_issues_access_token_with_app_credentials(monkeypatch) -> None:
    captured = {}

    def fake_post(url: str, *, json: dict, headers: dict, timeout: float) -> httpx.Response:
        captured["url"] = url
        captured["json"] = json
        captured["headers"] = headers
        captured["timeout"] = timeout
        return _response(url, {"access_token": "mock-access-token"})

    monkeypatch.setattr(httpx, "post", fake_post)

    client = KisDomesticClient(
        app_key="paper-app-key",
        app_secret="paper-secret",
        base_url="https://openapivts.koreainvestment.com:29443",
    )

    token = client.issue_access_token()

    assert token == "mock-access-token"
    assert captured["url"].endswith("/oauth2/tokenP")
    assert captured["json"] == {
        "grant_type": "client_credentials",
        "appkey": "paper-app-key",
        "appsecret": "paper-secret",
    }
    assert captured["headers"]["content-type"] == "application/json"


def test_kis_client_issues_approval_key_with_secretkey_field(monkeypatch) -> None:
    captured = {}

    def fake_post(url: str, *, json: dict, headers: dict, timeout: float) -> httpx.Response:
        captured["url"] = url
        captured["json"] = json
        captured["headers"] = headers
        return _response(url, {"approval_key": "mock-approval-key"})

    monkeypatch.setattr(httpx, "post", fake_post)

    client = KisDomesticClient(
        app_key="paper-app-key",
        app_secret="paper-secret",
        base_url="https://openapivts.koreainvestment.com:29443",
    )

    approval_key = client.issue_approval_key()

    assert approval_key == "mock-approval-key"
    assert captured["url"].endswith("/oauth2/Approval")
    assert captured["json"] == {
        "grant_type": "client_credentials",
        "appkey": "paper-app-key",
        "secretkey": "paper-secret",
    }


def test_fetch_domestic_quote_issues_access_token_when_missing(monkeypatch) -> None:
    posts = []
    gets = []

    def fake_post(url: str, *, json: dict, headers: dict, timeout: float) -> httpx.Response:
        posts.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        return _response(url, {"access_token": "fresh-token"})

    def fake_get(url: str, *, headers: dict, params: dict, timeout: float) -> httpx.Response:
        gets.append({"url": url, "headers": headers, "params": params, "timeout": timeout})
        request = httpx.Request("GET", url)
        return httpx.Response(200, json={"output": {"stck_prpr": "15780"}}, request=request)

    monkeypatch.setattr(httpx, "post", fake_post)
    monkeypatch.setattr(httpx, "get", fake_get)

    client = KisDomesticClient(
        app_key="paper-app-key",
        app_secret="paper-secret",
        access_token=None,
        base_url="https://openapivts.koreainvestment.com:29443",
    )

    payload = client.fetch_domestic_quote("360750")

    assert payload["output"]["stck_prpr"] == "15780"
    assert posts[0]["url"].endswith("/oauth2/tokenP")
    assert gets[0]["headers"]["authorization"] == "Bearer fresh-token"
