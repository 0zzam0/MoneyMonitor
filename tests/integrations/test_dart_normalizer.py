from app.integrations.opendart.normalizer import normalize_company_profile


def test_normalize_company_profile_maps_reference_shape(dart_company_payload) -> None:
    record = normalize_company_profile("00126380", dart_company_payload)

    assert record["corp_code"] == "00126380"
    assert record["stock_code"] == "360750"
    assert record["corp_name"] == "TIGER 미국S&P500 ETF"
    assert record["source"] == "opendart"
