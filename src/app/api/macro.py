from typing import List

from fastapi import APIRouter

from app.schemas.macro import MacroObservationResponse

router = APIRouter(prefix="/macro", tags=["macro"])


@router.get("/latest", response_model=List[MacroObservationResponse])
def get_latest_macro() -> List[MacroObservationResponse]:
    return []
