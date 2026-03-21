from app.db.models.asset import Asset
from app.db.models.signal_rule import SignalRule


def test_models_expose_expected_tablenames() -> None:
    assert Asset.__tablename__ == "assets"
    assert SignalRule.__tablename__ == "signal_rules"
