from typing import List, Optional

from pydantic import BaseModel, Field


class PortfolioScenarioItemRequest(BaseModel):
    ticker: str
    weight: float = Field(ge=0.0, le=1.0)


class PortfolioScenarioRequest(BaseModel):
    name: str
    description: Optional[str] = None
    items: List[PortfolioScenarioItemRequest]


class PortfolioScenarioResponse(PortfolioScenarioRequest):
    total_weight: float
