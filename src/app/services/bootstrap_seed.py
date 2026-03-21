import json
from pathlib import Path
from typing import Any, List

FIXTURES_DIR = Path("assets/fixtures")


def _load_fixture(name: str) -> List[dict[str, Any]]:
    path = FIXTURES_DIR / name
    return json.loads(path.read_text(encoding="utf-8"))


def load_seed_assets() -> List[dict[str, Any]]:
    return _load_fixture("seed_assets.json")


def load_seed_signal_rules() -> List[dict[str, Any]]:
    return _load_fixture("seed_signal_rules.json")
