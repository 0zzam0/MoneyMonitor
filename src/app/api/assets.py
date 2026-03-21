from typing import List

from fastapi import APIRouter

from app.schemas.asset import AssetResponse
from app.services.bootstrap_seed import load_seed_assets

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("", response_model=List[AssetResponse])
def list_assets() -> List[AssetResponse]:
    return [AssetResponse(**asset) for asset in load_seed_assets()]
