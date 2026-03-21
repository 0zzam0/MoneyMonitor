from typing import Optional

from pydantic import BaseModel


class MacroObservationResponse(BaseModel):
    series_code: str
    value: float
    previous_value: Optional[float] = None
    unit: str
    observed_at: str
