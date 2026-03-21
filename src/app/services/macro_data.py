from datetime import date
from typing import Dict, List

from sqlalchemy.orm import Session

from app.db.models.macro_observation import MacroObservation


def store_macro_records(session: Session, records: List[dict]) -> int:
    stored = 0
    for record in records:
        observed_at = date.fromisoformat(record["observed_at"])
        existing = (
            session.query(MacroObservation)
            .filter(
                MacroObservation.series_code == record["series_code"],
                MacroObservation.observed_at == observed_at,
            )
            .one_or_none()
        )
        if existing is not None:
            continue

        session.add(
            MacroObservation(
                series_code=record["series_code"],
                name=record["name"],
                region=record["region"],
                observed_at=observed_at,
                value=record["value"],
                unit=record["unit"],
                frequency=record["frequency"],
                source=record["source"],
            )
        )
        stored += 1

    session.commit()
    return stored


def list_latest_macro(session: Session) -> List[dict]:
    rows = (
        session.query(MacroObservation)
        .order_by(MacroObservation.series_code.asc(), MacroObservation.observed_at.desc())
        .all()
    )

    latest: Dict[str, dict] = {}
    previous: Dict[str, float] = {}
    for row in rows:
        if row.series_code not in latest:
            latest[row.series_code] = {
                "series_code": row.series_code,
                "value": row.value,
                "unit": row.unit,
                "observed_at": row.observed_at.isoformat(),
                "previous_value": None,
            }
        elif latest[row.series_code]["previous_value"] is None and row.series_code not in previous:
            previous[row.series_code] = row.value
            latest[row.series_code]["previous_value"] = row.value

    return [latest[key] for key in sorted(latest)]
