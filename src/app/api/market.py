from typing import List

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.market import MarketObservationResponse
from app.services.market_data import list_latest_market

router = APIRouter(prefix="/market", tags=["market"])
db_dependency = Depends(get_db)


@router.get("/latest", response_model=List[MarketObservationResponse])
def get_latest_market(
    request: Request,
    db: Session = db_dependency,
) -> List[MarketObservationResponse]:
    realtime = getattr(request.app.state, "kr_realtime", None)
    live_quotes = realtime.snapshot() if realtime is not None else {}
    return [
        MarketObservationResponse(**row)
        for row in list_latest_market(db, live_quotes=live_quotes)
    ]
