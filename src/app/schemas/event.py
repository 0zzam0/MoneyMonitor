from typing import List, Optional

from pydantic import BaseModel


class EventResponse(BaseModel):
    title: str
    category: str
    region: str
    occurred_at: str
    severity: float
    source: str
    original_url: Optional[str] = None
    tags: Optional[List[str]] = None
