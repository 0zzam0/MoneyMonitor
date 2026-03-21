from datetime import datetime
from typing import Dict, List

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models.asset import Asset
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
        ticker = SYMBOL_TO_TICKER.get(record["ticker"], record["ticker"])
        asset = session.query(Asset).filter(Asset.ticker == ticker).one_or_none()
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


def list_latest_market(session: Session) -> List[dict]:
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

    return [
        {
            "ticker": asset.ticker,
            "close": observation.close or 0.0,
            "change_percent": observation.change_percent or 0.0,
            "observed_at": observation.observed_at.isoformat(),
        }
        for observation, asset in rows
    ]
