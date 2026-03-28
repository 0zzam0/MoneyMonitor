from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.asset import AssetResponse
from app.services.assets import list_assets as list_asset_models

router = APIRouter(prefix="/assets", tags=["assets"])
db_dependency = Depends(get_db)


@router.get("", response_model=List[AssetResponse])
def list_assets(db: Session = db_dependency) -> List[AssetResponse]:
    assets = list_asset_models(db)
    return [
        AssetResponse(
            ticker=asset.ticker,
            name=asset.name,
            asset_type=asset.asset_type,
            region=asset.region,
            currency=asset.currency,
            safe_haven=asset.safe_haven,
            risk_asset=asset.risk_asset,
            inflation_hedge=asset.inflation_hedge,
            data_source=asset.data_source,
            country=asset.country,
            theme=asset.theme,
            vehicle=asset.vehicle,
            sensitivity_tags=asset.sensitivity_tags,
            learning_label=asset.learning_label,
        )
        for asset in assets
    ]
