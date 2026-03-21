from typing import List

from fastapi import APIRouter

from app.schemas.market import MarketObservationResponse

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/latest", response_model=List[MarketObservationResponse])
def get_latest_market() -> List[MarketObservationResponse]:
    return []
