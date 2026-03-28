from typing import List, Optional

from pydantic import BaseModel


class InterpretationTagResponse(BaseModel):
    key: str
    label: str
    tone: str
    count: int


class DashboardAssetResponse(BaseModel):
    ticker: str
    name: str
    country: str
    theme: str
    vehicle: str
    learning_label: Optional[str] = None
    sensitivity_tags: List[str]
    close: Optional[float] = None
    change_percent: Optional[float] = None
    observed_at: Optional[str] = None


class HeadlineCardResponse(BaseModel):
    title: str
    headline: str
    why_it_matters: str
    affected_assets: List[str]
    confidence: float
    tags: List[str]
    occurred_at: str
    source: str


class RefreshActionResponse(BaseModel):
    job_name: str
    label: str


class DashboardRealtimeStatusResponse(BaseModel):
    key: str
    label: str
    message: str
    configured: bool
    connected: bool
    market_phase: str
    stale: bool
    last_quote_at: Optional[str] = None


class DashboardOverviewResponse(BaseModel):
    headline_cards: List[HeadlineCardResponse]
    interpretation_tags: List[InterpretationTagResponse]
    affected_assets: List[DashboardAssetResponse]
    market_board: dict[str, List[DashboardAssetResponse]]
    realtime_status: DashboardRealtimeStatusResponse
    refresh_actions: List[RefreshActionResponse]
