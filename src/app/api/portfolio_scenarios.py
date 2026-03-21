from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.portfolio_scenario import PortfolioScenarioRequest, PortfolioScenarioResponse
from app.services.portfolio_scenarios import create_scenario, list_scenarios

router = APIRouter(prefix="/portfolio-scenarios", tags=["portfolio-scenarios"])
db_dependency = Depends(get_db)


@router.get("", response_model=List[PortfolioScenarioResponse])
def list_portfolio_scenarios(db: Session = db_dependency) -> List[PortfolioScenarioResponse]:
    return list_scenarios(db)


@router.post("", response_model=PortfolioScenarioResponse)
def create_portfolio_scenario(
    payload: PortfolioScenarioRequest,
    db: Session = db_dependency,
) -> PortfolioScenarioResponse:
    try:
        return create_scenario(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
