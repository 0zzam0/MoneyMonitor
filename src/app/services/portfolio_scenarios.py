from datetime import datetime, timezone
from typing import List

from sqlalchemy.orm import Session

from app.db.models.asset import Asset
from app.db.models.portfolio_scenario import PortfolioScenario, PortfolioScenarioItem
from app.schemas.portfolio_scenario import PortfolioScenarioRequest, PortfolioScenarioResponse


def validate_weights(items: List[dict]) -> bool:
    total = round(sum(item["weight"] for item in items), 6)
    return total == 1.0


def build_scenario_response(payload: PortfolioScenarioRequest) -> PortfolioScenarioResponse:
    items = [item.model_dump() for item in payload.items]
    total = round(sum(item["weight"] for item in items), 6)
    return PortfolioScenarioResponse(
        name=payload.name,
        description=payload.description,
        items=payload.items,
        total_weight=total,
    )


def list_scenarios(session: Session) -> List[PortfolioScenarioResponse]:
    scenarios = session.query(PortfolioScenario).order_by(PortfolioScenario.created_at.asc()).all()
    return [_to_response(scenario) for scenario in scenarios]


def create_scenario(
    session: Session,
    payload: PortfolioScenarioRequest,
) -> PortfolioScenarioResponse:
    items = [item.model_dump() for item in payload.items]
    if not validate_weights(items):
        raise ValueError("Scenario weights must total 1.0")

    scenario = PortfolioScenario(
        name=payload.name,
        description=payload.description,
        created_at=datetime.now(timezone.utc),
    )
    session.add(scenario)
    session.flush()

    for item in payload.items:
        asset = session.query(Asset).filter(Asset.ticker == item.ticker).one_or_none()
        if asset is None:
            raise ValueError("Unknown asset ticker")
        session.add(
            PortfolioScenarioItem(
                scenario_id=scenario.id,
                asset_id=asset.id,
                weight=item.weight,
            )
        )

    session.commit()
    session.refresh(scenario)
    return _to_response(scenario)


def _to_response(scenario: PortfolioScenario) -> PortfolioScenarioResponse:
    items = [
        {"ticker": item.asset.ticker, "weight": item.weight}
        for item in sorted(scenario.items, key=lambda value: value.asset.ticker)
    ]
    total = round(sum(item["weight"] for item in items), 6)
    return PortfolioScenarioResponse(
        name=scenario.name,
        description=scenario.description,
        items=items,
        total_weight=total,
    )
