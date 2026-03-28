from datetime import datetime
from typing import Any, Dict, List


def normalize_daily_adjusted_series(symbol: str, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    series = payload.get("Time Series (Daily)", {})
    normalized: List[Dict[str, Any]] = []

    for observed_at, values in sorted(series.items(), reverse=True):
        close = float(values["4. close"])
        open_price = float(values["1. open"])
        adjusted_close = float(values.get("5. adjusted close", values["4. close"]))
        volume = float(values.get("6. volume", values.get("5. volume", 0)))
        normalized.append(
            {
                "ticker": symbol,
                "observed_at": datetime.strptime(observed_at, "%Y-%m-%d").isoformat(),
                "open": open_price,
                "high": float(values["2. high"]),
                "low": float(values["3. low"]),
                "close": close,
                "adjusted_close": adjusted_close,
                "volume": volume,
                "change_percent": round(((close - open_price) / open_price) * 100, 4),
                "source": "alpha_vantage",
            }
        )

    return normalized
