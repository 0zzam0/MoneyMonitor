from app.integrations.alpha_vantage.normalizer import normalize_daily_adjusted_series


def test_normalize_daily_adjusted_series_maps_market_observation(alpha_vantage_payload) -> None:
    records = normalize_daily_adjusted_series("SPY", alpha_vantage_payload)

    assert records[0]["ticker"] == "SPY"
    assert records[0]["close"] == 528.55
    assert records[0]["observed_at"] == "2026-03-20T00:00:00"
    assert records[0]["change_percent"] > 0
