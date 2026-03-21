from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.event import EventResponse
from app.services.event_data import list_recent_events

router = APIRouter(prefix="/events", tags=["events"])
db_dependency = Depends(get_db)


@router.get("", response_model=List[EventResponse])
def list_events(db: Session = db_dependency) -> List[EventResponse]:
    return [EventResponse(**row) for row in list_recent_events(db)]
