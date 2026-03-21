from app.services.signal_engine import build_signals_for_event, build_signals_for_macro_observation


def test_middle_east_event_emits_oil_and_risk_off_signals() -> None:
    event = {
        "category": "geopolitics",
        "region": "MiddleEast",
        "tags": ["oil", "conflict"],
        "severity": 0.9,
    }

    signals = build_signals_for_event(event, rules=[])
    signal_types = {signal["signal_type"] for signal in signals}

    assert "oil_shock" in signal_types
    assert "risk_off" in signal_types


def test_cpi_surprise_generates_usd_and_risk_signals() -> None:
    observation = {
        "series_code": "CPIAUCSL",
        "value": 3.3,
        "previous_value": 3.1,
        "tags": ["cpi_surprise_up"],
    }

    signals = build_signals_for_macro_observation(observation)
    signal_types = {signal["signal_type"] for signal in signals}

    assert "usd_bullish" in signal_types
    assert "risk_off" in signal_types
