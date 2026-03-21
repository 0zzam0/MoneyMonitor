from typing import Callable, Dict


def _noop_job() -> dict[str, str]:
    return {"status": "accepted"}


JOB_REGISTRY: Dict[str, Callable[[], dict[str, str]]] = {
    "fetch_macro": _noop_job,
    "fetch_market": _noop_job,
    "fetch_news": _noop_job,
    "refresh_signals": _noop_job,
}


def run_job(job_name: str) -> dict[str, str]:
    return JOB_REGISTRY[job_name]()
