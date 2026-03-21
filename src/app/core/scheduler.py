from typing import Any, Callable, Dict

from app.services.ingestion.macro import fetch_macro_series
from app.services.ingestion.market import fetch_market_series
from app.services.ingestion.news import fetch_news_events
from app.services.signal_engine import build_signals_for_event, build_signals_for_macro_observation


def _fetch_macro_job() -> Dict[str, Any]:
    records = fetch_macro_series()
    return {"status": "accepted", "records": len(records)}


def _fetch_market_job() -> Dict[str, Any]:
    records = fetch_market_series()
    return {"status": "accepted", "records": len(records)}


def _fetch_news_job() -> Dict[str, Any]:
    records = fetch_news_events()
    return {"status": "accepted", "records": len(records)}


def _refresh_signals_job() -> Dict[str, Any]:
    event_signals = build_signals_for_event(
        {
            "category": "geopolitics",
            "region": "MiddleEast",
            "tags": ["oil", "conflict"],
            "severity": 0.9,
        },
        rules=[],
    )
    macro_signals = build_signals_for_macro_observation(
        {
            "series_code": "CPIAUCSL",
            "value": 3.3,
            "previous_value": 3.1,
            "tags": ["cpi_surprise_up"],
        }
    )
    return {"status": "accepted", "records": len(event_signals) + len(macro_signals)}


JOB_REGISTRY: Dict[str, Callable[[], Dict[str, Any]]] = {
    "fetch_macro": _fetch_macro_job,
    "fetch_market": _fetch_market_job,
    "fetch_news": _fetch_news_job,
    "refresh_signals": _refresh_signals_job,
}


def run_job(job_name: str) -> Dict[str, Any]:
    return JOB_REGISTRY[job_name]()
