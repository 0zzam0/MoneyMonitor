from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.market import MarketObservationResponse
from app.services.market_data import list_latest_market

router = APIRouter(prefix="/market", tags=["market"])
db_dependency = Depends(get_db)


@router.get("/latest", response_model=List[MarketObservationResponse])
def get_latest_market(db: Session = db_dependency) -> List[MarketObservationResponse]:
    return [MarketObservationResponse(**row) for row in list_latest_market(db)]
