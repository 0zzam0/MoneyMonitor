from datetime import datetime, timezone
from typing import List

from sqlalchemy.orm import Session

from app.db.models.event import Event
from app.db.models.macro_observation import MacroObservation
from app.db.models.signal import Signal
from app.services.signal_engine import build_signals_for_event, build_signals_for_macro_observation


def refresh_signals(session: Session) -> int:
    session.query(Signal).delete()
    session.flush()

    stored = 0

    events = session.query(Event).order_by(Event.occurred_at.desc()).limit(25).all()
    for event in events:
        payload = {
            "category": event.category,
            "region": event.region,
            "tags": event.tags or [],
            "severity": event.severity,
        }
        for signal in build_signals_for_event(payload, rules=[]):
            session.add(
                Signal(
                    event_id=event.id,
                    signal_type=signal["signal_type"],
                    confidence=signal["confidence"],
                    horizon=signal["horizon"],
                    direction=signal["direction"],
                    strength=signal["strength"],
                    rationale=signal["rationale"],
                    generated_at=datetime.now(timezone.utc),
                )
            )
            stored += 1

    latest_macro = (
        session.query(MacroObservation)
        .order_by(MacroObservation.series_code.asc(), MacroObservation.observed_at.desc())
        .all()
    )
    seen_series = set()
    previous_values = {}
    for row in latest_macro:
        if row.series_code in seen_series and row.series_code not in previous_values:
            previous_values[row.series_code] = row.value
        else:
            seen_series.add(row.series_code)

    seen_series.clear()
    for row in latest_macro:
        if row.series_code in seen_series:
            continue
        seen_series.add(row.series_code)
        payload = {
            "series_code": row.series_code,
            "value": row.value,
            "previous_value": previous_values.get(row.series_code, row.value),
            "tags": [],
        }
        for signal in build_signals_for_macro_observation(payload):
            session.add(
                Signal(
                    event_id=None,
                    signal_type=signal["signal_type"],
                    confidence=signal["confidence"],
                    horizon=signal["horizon"],
                    direction=signal["direction"],
                    strength=signal["strength"],
                    rationale=signal["rationale"],
                    generated_at=datetime.now(timezone.utc),
                )
            )
            stored += 1

    session.commit()
    return stored


def list_recent_signals(session: Session) -> List[dict]:
    rows = session.query(Signal).order_by(Signal.generated_at.desc()).limit(50).all()
    return [
        {
            "signal_type": row.signal_type,
            "direction": row.direction,
            "strength": row.strength,
            "confidence": row.confidence,
            "horizon": row.horizon,
            "rationale": row.rationale or "",
        }
        for row in rows
    ]
