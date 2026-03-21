from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.signal import SignalResponse
from app.services.signal_data import list_recent_signals

router = APIRouter(prefix="/signals", tags=["signals"])
db_dependency = Depends(get_db)


@router.get("", response_model=List[SignalResponse])
def list_signals(db: Session = db_dependency) -> List[SignalResponse]:
    return [SignalResponse(**row) for row in list_recent_signals(db)]
