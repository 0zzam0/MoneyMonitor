import json
from pathlib import Path
from typing import Any, List

from sqlalchemy.orm import Session

from app.db.models.asset import Asset
from app.db.models.asset_provider_map import AssetProviderMap
from app.db.models.signal_rule import SignalRule

FIXTURES_DIR = Path("assets/fixtures")


def _load_fixture(name: str) -> List[dict[str, Any]]:
    path = FIXTURES_DIR / name
    return json.loads(path.read_text(encoding="utf-8"))


def load_seed_assets() -> List[dict[str, Any]]:
    return _load_fixture("seed_assets.json")


def load_seed_signal_rules() -> List[dict[str, Any]]:
    return _load_fixture("seed_signal_rules.json")


def load_seed_asset_provider_maps() -> List[dict[str, Any]]:
    return _load_fixture("seed_asset_provider_maps.json")


def seed_assets(session: Session) -> None:
    for payload in load_seed_assets():
        existing = session.query(Asset).filter(Asset.ticker == payload["ticker"]).one_or_none()
        if existing is None:
            session.add(Asset(**payload))
    session.commit()


def seed_signal_rules(session: Session) -> None:
    for payload in load_seed_signal_rules():
        existing = (
            session.query(SignalRule)
            .filter(SignalRule.rule_code == payload["rule_code"])
            .one_or_none()
        )
        if existing is None:
            session.add(SignalRule(**payload))
    session.commit()


def seed_asset_provider_maps(session: Session) -> None:
    for payload in load_seed_asset_provider_maps():
        asset = session.query(Asset).filter(Asset.ticker == payload["ticker"]).one_or_none()
        if asset is None:
            continue

        existing = (
            session.query(AssetProviderMap)
            .filter(
                AssetProviderMap.asset_id == asset.id,
                AssetProviderMap.provider == payload["provider"],
                AssetProviderMap.provider_kind == payload.get("provider_kind", "market"),
            )
            .one_or_none()
        )
        if existing is None:
            session.add(
                AssetProviderMap(
                    asset_id=asset.id,
                    provider=payload["provider"],
                    provider_symbol=payload["provider_symbol"],
                    provider_kind=payload.get("provider_kind", "market"),
                )
            )
    session.commit()
