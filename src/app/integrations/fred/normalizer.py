from datetime import datetime
from typing import Any, Dict, List

SERIES_METADATA: Dict[str, Dict[str, str]] = {
    "CPIAUCSL": {"name": "US CPI", "region": "US", "unit": "index", "frequency": "monthly"},
    "UNRATE": {
        "name": "US Unemployment Rate",
        "region": "US",
        "unit": "percent",
        "frequency": "monthly",
    },
    "FEDFUNDS": {
        "name": "Federal Funds Rate",
        "region": "US",
        "unit": "percent",
        "frequency": "monthly",
    },
    "DGS2": {
        "name": "US 2Y Treasury Yield",
        "region": "US",
        "unit": "percent",
        "frequency": "daily",
    },
    "DGS10": {
        "name": "US 10Y Treasury Yield",
        "region": "US",
        "unit": "percent",
        "frequency": "daily",
    },
}


def normalize_fred_observations(series_code: str, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    metadata = SERIES_METADATA.get(
        series_code,
        {"name": series_code, "region": "US", "unit": "value", "frequency": "unknown"},
    )
    normalized: List[Dict[str, Any]] = []

    for item in payload.get("observations", []):
        value = item.get("value")
        if value in (None, ".", ""):
            continue
        normalized.append(
            {
                "series_code": series_code,
                "name": metadata["name"],
                "region": metadata["region"],
                "observed_at": datetime.strptime(item["date"], "%Y-%m-%d").date().isoformat(),
                "value": float(value),
                "unit": metadata["unit"],
                "frequency": metadata["frequency"],
                "source": "fred",
            }
        )

    return normalized
