from typing import List

from fastapi import APIRouter

from app.schemas.event import EventResponse

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=List[EventResponse])
def list_events() -> List[EventResponse]:
    return []
