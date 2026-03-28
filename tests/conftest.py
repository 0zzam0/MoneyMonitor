import json
from pathlib import Path
from typing import Any, Dict

import pytest

FIXTURES = Path("assets/fixtures")


def _load(name: str) -> Dict[str, Any]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def fred_payload() -> Dict[str, Any]:
    return _load("fred_series_observations.json")


@pytest.fixture
def alpha_vantage_payload() -> Dict[str, Any]:
    return _load("alpha_vantage_daily_adjusted.json")


@pytest.fixture
def newsapi_payload() -> Dict[str, Any]:
    return _load("newsapi_articles.json")


@pytest.fixture
def kis_quote_payload() -> Dict[str, Any]:
    return _load("kis_domestic_price.json")


@pytest.fixture
def dart_company_payload() -> Dict[str, Any]:
    return _load("dart_company.json")
