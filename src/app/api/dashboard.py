from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.dashboard import DashboardAssetResponse, DashboardOverviewResponse
from app.services.dashboard_data import get_dashboard_overview
from app.services.market_data import list_dashboard_assets

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
db_dependency = Depends(get_db)


@router.get("/overview", response_model=DashboardOverviewResponse)
def dashboard_overview(request: Request, db: Session = db_dependency) -> DashboardOverviewResponse:
    realtime = getattr(request.app.state, "kr_realtime", None)
    return DashboardOverviewResponse(
        **get_dashboard_overview(
            db,
            live_quotes=_live_quotes(request),
            realtime_status=realtime.status() if realtime is not None else None,
        )
    )


@router.get("/assets", response_model=List[DashboardAssetResponse])
def dashboard_assets(
    request: Request,
    country: Optional[str] = Query(default=None),
    theme: Optional[str] = Query(default=None),
    vehicle: Optional[str] = Query(default=None),
    tag: Optional[str] = Query(default=None),
    db: Session = db_dependency,
) -> List[DashboardAssetResponse]:
    return [
        DashboardAssetResponse(**row)
        for row in list_dashboard_assets(
            db,
            country=country,
            theme=theme,
            vehicle=vehicle,
            tag=tag,
            live_quotes=_live_quotes(request),
        )
    ]


def _live_quotes(request: Request) -> dict:
    realtime = getattr(request.app.state, "kr_realtime", None)
    if realtime is None:
        return {}
    return realtime.snapshot()
