from typing import Any, Callable, Dict

from app.db.session import get_session_factory
from app.services.event_data import store_event_records
from app.services.ingestion.macro import fetch_macro_series
from app.services.ingestion.market import fetch_market_series
from app.services.ingestion.news import fetch_news_events
from app.services.macro_data import store_macro_records
from app.services.market_data import store_market_records
from app.services.signal_data import refresh_signals


def _fetch_macro_job() -> Dict[str, Any]:
    db = get_session_factory()()
    try:
        records = fetch_macro_series()
        stored = store_macro_records(db, records)
        return {"status": "accepted", "records": stored}
    finally:
        db.close()


def _fetch_market_job() -> Dict[str, Any]:
    db = get_session_factory()()
    try:
        records = fetch_market_series()
        stored = store_market_records(db, records)
        return {"status": "accepted", "records": stored}
    finally:
        db.close()


def _fetch_news_job() -> Dict[str, Any]:
    db = get_session_factory()()
    try:
        records = fetch_news_events()
        stored = store_event_records(db, records)
        return {"status": "accepted", "records": stored}
    finally:
        db.close()


def _refresh_signals_job() -> Dict[str, Any]:
    db = get_session_factory()()
    try:
        stored = refresh_signals(db)
        return {"status": "accepted", "records": stored}
    finally:
        db.close()


JOB_REGISTRY: Dict[str, Callable[[], Dict[str, Any]]] = {
    "fetch_macro": _fetch_macro_job,
    "fetch_market": _fetch_market_job,
    "fetch_news": _fetch_news_job,
    "refresh_signals": _refresh_signals_job,
}


def run_job(job_name: str) -> Dict[str, Any]:
    return JOB_REGISTRY[job_name]()
