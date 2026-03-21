from datetime import datetime
from typing import List

from sqlalchemy.orm import Session

from app.db.models.event import Event


def store_event_records(session: Session, records: List[dict]) -> int:
    stored = 0
    for record in records:
        existing = (
            session.query(Event)
            .filter(
                Event.source == record["source"],
                Event.original_url == record.get("original_url"),
            )
            .one_or_none()
        )
        if existing is not None:
            continue

        occurred_at = datetime.fromisoformat(record["occurred_at"].replace("Z", "+00:00"))
        session.add(
            Event(
                external_id=record.get("external_id"),
                title=record["title"],
                summary=record.get("summary"),
                occurred_at=occurred_at,
                country=record.get("country"),
                region=record["region"],
                category=record["category"],
                severity=record["severity"],
                source=record["source"],
                original_url=record.get("original_url"),
                raw_text=record.get("raw_text"),
                tags=record.get("tags"),
            )
        )
        stored += 1

    session.commit()
    return stored


def list_recent_events(session: Session) -> List[dict]:
    rows = session.query(Event).order_by(Event.occurred_at.desc()).limit(50).all()
    return [
        {
            "title": row.title,
            "category": row.category,
            "region": row.region,
            "occurred_at": row.occurred_at.isoformat(),
            "severity": row.severity,
            "source": row.source,
            "original_url": row.original_url,
            "tags": row.tags,
        }
        for row in rows
    ]
