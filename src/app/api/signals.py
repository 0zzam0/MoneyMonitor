from typing import List

from fastapi import APIRouter

from app.schemas.signal import SignalResponse
from app.services.signal_engine import build_signals_for_event, build_signals_for_macro_observation

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("", response_model=List[SignalResponse])
def list_signals() -> List[SignalResponse]:
    event = {
        "category": "geopolitics",
        "region": "MiddleEast",
        "tags": ["oil", "conflict"],
        "severity": 0.9,
    }
    macro = {
        "series_code": "CPIAUCSL",
        "value": 3.3,
        "previous_value": 3.1,
        "tags": ["cpi_surprise_up"],
    }
    signals = build_signals_for_event(event, rules=[]) + build_signals_for_macro_observation(macro)
    return [SignalResponse(**signal) for signal in signals]
