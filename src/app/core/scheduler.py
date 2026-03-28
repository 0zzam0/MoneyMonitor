from typing import Any, Callable, Dict

from apscheduler.schedulers.background import BackgroundScheduler

from app.db.session import get_session_factory
from app.services.event_data import store_event_records
from app.services.ingestion.macro import fetch_macro_series
from app.services.ingestion.market import fetch_kr_market_series, fetch_market_series
from app.services.ingestion.news import fetch_news_events
from app.services.macro_data import store_macro_records
from app.services.market_data import store_market_records
from app.services.reference_data import refresh_reference_data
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


def _fetch_market_kr_job() -> Dict[str, Any]:
    db = get_session_factory()()
    try:
        records = fetch_kr_market_series()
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


def _refresh_reference_data_job() -> Dict[str, Any]:
    db = get_session_factory()()
    try:
        stored = refresh_reference_data(db)
        return {"status": "accepted", "records": stored}
    finally:
        db.close()


JOB_REGISTRY: Dict[str, Callable[[], Dict[str, Any]]] = {
    "fetch_macro": _fetch_macro_job,
    "fetch_market": _fetch_market_job,
    "fetch_market_us": _fetch_market_job,
    "fetch_market_kr": _fetch_market_kr_job,
    "fetch_news": _fetch_news_job,
    "refresh_signals": _refresh_signals_job,
    "refresh_reference_data": _refresh_reference_data_job,
}


def build_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="UTC", daemon=True)
    scheduler.add_job(
        _fetch_macro_job,
        "interval",
        hours=24,
        id="fetch_macro",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.add_job(
        _fetch_market_job,
        "interval",
        minutes=30,
        id="fetch_market",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.add_job(
        _fetch_market_kr_job,
        "interval",
        minutes=30,
        id="fetch_market_kr",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.add_job(
        _fetch_news_job,
        "interval",
        minutes=15,
        id="fetch_news",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.add_job(
        _refresh_signals_job,
        "interval",
        minutes=15,
        id="refresh_signals",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.add_job(
        _refresh_reference_data_job,
        "interval",
        hours=12,
        id="refresh_reference_data",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    return scheduler


def run_job(job_name: str) -> Dict[str, Any]:
    return JOB_REGISTRY[job_name]()
