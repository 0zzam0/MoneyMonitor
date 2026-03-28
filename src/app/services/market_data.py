from datetime import datetime
from typing import Dict, List, Mapping, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models.asset import Asset
from app.db.models.asset_provider_map import AssetProviderMap
from app.db.models.market_observation import MarketObservation

SYMBOL_TO_TICKER: Dict[str, str] = {
    "SPY": "SPY",
    "QQQ": "QQQ",
    "GLD": "GOLD",
    "UUP": "DXY",
    "USO": "WTI",
    "VIXY": "VIX",
}


def store_market_records(session: Session, records: List[dict]) -> int:
    stored = 0
    for record in records:
        asset = _resolve_asset(
            session,
            provider=record.get("source", "alpha_vantage"),
            symbol=record["ticker"],
        )
        if asset is None:
            continue

        observed_at = datetime.fromisoformat(record["observed_at"])
        existing = (
            session.query(MarketObservation)
            .filter(
                MarketObservation.asset_id == asset.id,
                MarketObservation.observed_at == observed_at,
            )
            .one_or_none()
        )
        if existing is not None:
            continue

        session.add(
            MarketObservation(
                asset_id=asset.id,
                observed_at=observed_at,
                open=record.get("open"),
                high=record.get("high"),
                low=record.get("low"),
                close=record.get("close"),
                adjusted_close=record.get("adjusted_close"),
                volume=record.get("volume"),
                change_percent=record.get("change_percent"),
                source=record.get("source", "alpha_vantage"),
            )
        )
        stored += 1

    session.commit()
    return stored


def list_latest_market(
    session: Session,
    live_quotes: Optional[Mapping[str, dict]] = None,
) -> List[dict]:
    latest_per_asset = (
        session.query(
            MarketObservation.asset_id.label("asset_id"),
            func.max(MarketObservation.observed_at).label("observed_at"),
        )
        .group_by(MarketObservation.asset_id)
        .subquery()
    )

    rows = (
        session.query(MarketObservation, Asset)
        .join(Asset, Asset.id == MarketObservation.asset_id)
        .join(
            latest_per_asset,
            (latest_per_asset.c.asset_id == MarketObservation.asset_id)
            & (latest_per_asset.c.observed_at == MarketObservation.observed_at),
        )
        .order_by(Asset.ticker.asc())
        .all()
    )

    rows = [
        {
            "ticker": asset.ticker,
            "close": observation.close or 0.0,
            "change_percent": observation.change_percent or 0.0,
            "observed_at": observation.observed_at.isoformat(),
        }
        for observation, asset in rows
    ]
    return [_apply_live_quote(row, live_quotes) for row in rows]


def list_dashboard_assets(
    session: Session,
    country: Optional[str] = None,
    theme: Optional[str] = None,
    vehicle: Optional[str] = None,
    tag: Optional[str] = None,
    live_quotes: Optional[Mapping[str, dict]] = None,
) -> List[dict]:
    latest_per_asset = (
        session.query(
            MarketObservation.asset_id.label("asset_id"),
            func.max(MarketObservation.observed_at).label("observed_at"),
        )
        .group_by(MarketObservation.asset_id)
        .subquery()
    )

    rows = (
        session.query(Asset, MarketObservation)
        .outerjoin(latest_per_asset, latest_per_asset.c.asset_id == Asset.id)
        .outerjoin(
            MarketObservation,
            (MarketObservation.asset_id == Asset.id)
            & (MarketObservation.observed_at == latest_per_asset.c.observed_at),
        )
        .order_by(Asset.country.asc().nullslast(), Asset.ticker.asc())
        .all()
    )

    assets = [
        _apply_live_quote(_asset_row(asset, observation), live_quotes)
        for asset, observation in rows
    ]
    if country:
        assets = [asset for asset in assets if asset["country"] == country]
    if theme:
        assets = [asset for asset in assets if asset["theme"] == theme]
    if vehicle:
        assets = [asset for asset in assets if asset["vehicle"] == vehicle]
    if tag:
        assets = [asset for asset in assets if tag in (asset["sensitivity_tags"] or [])]
    return assets


def _resolve_asset(session: Session, provider: str, symbol: str) -> Optional[Asset]:
    mapping = (
        session.query(AssetProviderMap)
        .join(Asset, Asset.id == AssetProviderMap.asset_id)
        .filter(
            AssetProviderMap.provider == provider,
            AssetProviderMap.provider_kind == "market",
            AssetProviderMap.provider_symbol == symbol,
        )
        .one_or_none()
    )
    if mapping is not None:
        return mapping.asset

    ticker = SYMBOL_TO_TICKER.get(symbol, symbol)
    return session.query(Asset).filter(Asset.ticker == ticker).one_or_none()


def _asset_row(asset: Asset, observation: Optional[MarketObservation]) -> dict:
    return {
        "ticker": asset.ticker,
        "name": asset.name,
        "country": asset.country or asset.region,
        "theme": asset.theme or "general",
        "vehicle": asset.vehicle or asset.asset_type,
        "learning_label": asset.learning_label,
        "sensitivity_tags": asset.sensitivity_tags or [],
        "close": observation.close if observation is not None else None,
        "change_percent": observation.change_percent if observation is not None else None,
        "observed_at": observation.observed_at.isoformat() if observation is not None else None,
    }


def _apply_live_quote(row: dict, live_quotes: Optional[Mapping[str, dict]]) -> dict:
    if live_quotes is None:
        return row

    live_quote = live_quotes.get(row["ticker"])
    if live_quote is None:
        return row

    updated = dict(row)
    if live_quote.get("close") is not None:
        updated["close"] = live_quote["close"]
    if live_quote.get("change_percent") is not None:
        updated["change_percent"] = live_quote["change_percent"]
    if live_quote.get("observed_at") is not None:
        updated["observed_at"] = live_quote["observed_at"]
    return updated
