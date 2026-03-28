from app.integrations.alpha_vantage.normalizer import normalize_daily_adjusted_series


def test_normalize_daily_adjusted_series_maps_market_observation(alpha_vantage_payload) -> None:
    records = normalize_daily_adjusted_series("SPY", alpha_vantage_payload)

    assert records[0]["ticker"] == "SPY"
    assert records[0]["close"] == 528.55
    assert records[0]["observed_at"] == "2026-03-20T00:00:00"
    assert records[0]["change_percent"] > 0


def test_normalize_daily_adjusted_series_accepts_free_daily_payload() -> None:
    payload = {
        "Meta Data": {"2. Symbol": "SPY"},
        "Time Series (Daily)": {
            "2026-03-20": {
                "1. open": "524.10",
                "2. high": "529.00",
                "3. low": "523.50",
                "4. close": "528.55",
                "5. volume": "75432123",
            }
        },
    }

    records = normalize_daily_adjusted_series("SPY", payload)

    assert records[0]["adjusted_close"] == 528.55
    assert records[0]["volume"] == 75432123.0
