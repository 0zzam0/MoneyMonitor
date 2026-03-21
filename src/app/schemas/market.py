from pydantic import BaseModel


class MarketObservationResponse(BaseModel):
    ticker: str
    close: float
    change_percent: float
    observed_at: str
