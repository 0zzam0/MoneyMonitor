from typing import List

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
