from app.services.portfolio_scenarios import validate_weights


def test_validate_weights_requires_100_percent_total() -> None:
    items = [{"ticker": "SPY", "weight": 0.6}, {"ticker": "GOLD", "weight": 0.3}]

    assert validate_weights(items) is False
