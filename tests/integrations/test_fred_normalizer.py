from app.integrations.fred.normalizer import normalize_fred_observations


def test_normalize_fred_observations_maps_series_to_internal_shape(fred_payload) -> None:
    records = normalize_fred_observations("CPIAUCSL", fred_payload)

    assert records[0]["series_code"] == "CPIAUCSL"
    assert records[0]["observed_at"] == "2026-01-01"
    assert records[0]["value"] == 318.45
    assert len(records) == 2
