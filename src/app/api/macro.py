from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.macro import MacroObservationResponse
from app.services.macro_data import list_latest_macro

router = APIRouter(prefix="/macro", tags=["macro"])
db_dependency = Depends(get_db)


@router.get("/latest", response_model=List[MacroObservationResponse])
def get_latest_macro(db: Session = db_dependency) -> List[MacroObservationResponse]:
    return [MacroObservationResponse(**row) for row in list_latest_macro(db)]
