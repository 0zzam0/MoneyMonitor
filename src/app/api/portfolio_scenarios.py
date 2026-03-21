from typing import List

from fastapi import APIRouter, HTTPException

from app.schemas.portfolio_scenario import PortfolioScenarioRequest, PortfolioScenarioResponse
from app.services.portfolio_scenarios import build_scenario_response, validate_weights

router = APIRouter(prefix="/portfolio-scenarios", tags=["portfolio-scenarios"])

_SCENARIOS: List[PortfolioScenarioResponse] = []


@router.get("", response_model=List[PortfolioScenarioResponse])
def list_portfolio_scenarios() -> List[PortfolioScenarioResponse]:
    return _SCENARIOS


@router.post("", response_model=PortfolioScenarioResponse)
def create_portfolio_scenario(payload: PortfolioScenarioRequest) -> PortfolioScenarioResponse:
    items = [item.model_dump() for item in payload.items]
    if not validate_weights(items):
        raise HTTPException(status_code=400, detail="Scenario weights must total 1.0")

    response = build_scenario_response(payload)
    _SCENARIOS.append(response)
    return response
