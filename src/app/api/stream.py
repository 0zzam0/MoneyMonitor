from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app.services.kr_realtime import NullKrRealtimeService

router = APIRouter(prefix="/stream", tags=["stream"])


@router.get("/market/kr")
async def stream_kr_market(request: Request) -> StreamingResponse:
    realtime = getattr(request.app.state, "kr_realtime", None) or NullKrRealtimeService()
    return StreamingResponse(
        realtime.stream(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
