from app.services.bootstrap_seed import load_seed_assets, load_seed_signal_rules


def test_seed_payload_contains_core_assets() -> None:
    assets = load_seed_assets()
    tickers = {asset["ticker"] for asset in assets}

    assert {"USDKRW", "DXY", "GOLD", "SPY", "QQQ", "US10Y", "WTI", "VIX"} <= tickers


def test_seed_rules_include_oil_shock_mapping() -> None:
    rules = load_seed_signal_rules()
    rule_codes = {rule["rule_code"] for rule in rules}

    assert "geo-middle-east-oil" in rule_codes
