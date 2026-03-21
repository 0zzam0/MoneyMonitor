from pydantic import BaseModel


class SignalResponse(BaseModel):
    signal_type: str
    direction: str
    strength: float
    confidence: float
    horizon: str
    rationale: str
