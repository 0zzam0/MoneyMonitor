import asyncio
import json
import logging
from contextlib import suppress
from datetime import datetime, time
from typing import Any, AsyncIterator, Dict, Iterable, Optional, Set, Tuple
from zoneinfo import ZoneInfo

from fastapi import Request

from app.core.config import Settings
from app.integrations.kis.client import KisDomesticClient
from app.integrations.kis.normalizer import parse_realtime_trade_frame

logger = logging.getLogger(__name__)
KST = ZoneInfo("Asia/Seoul")
KRX_OPEN = time(hour=9, minute=0)
KRX_CLOSE = time(hour=15, minute=30)
STALE_AFTER_SECONDS = 15 * 60


class KrRealtimeService:
    def __init__(
        self,
        settings: Settings,
        symbols: Iterable[str],
        client: Optional[KisDomesticClient] = None,
        reconnect_delay: float = 5.0,
    ) -> None:
        self.settings = settings
        self.symbols = list(dict.fromkeys(symbols))
        self.client = client or KisDomesticClient(
            app_key=settings.kis_app_key,
            app_secret=settings.kis_app_secret,
            access_token=settings.kis_access_token,
            base_url=settings.kis_base_url,
        )
        self.reconnect_delay = reconnect_delay
        self._task: Optional[asyncio.Task] = None
        self._listeners: Set[asyncio.Queue[Tuple[str, Dict[str, Any]]]] = set()
        self._quotes: Dict[str, Dict[str, Any]] = {}
        self._connected = False
        self._stop_requested = False

    def snapshot(self) -> Dict[str, Dict[str, Any]]:
        return dict(self._quotes)

    def status(self) -> Dict[str, Any]:
        return build_realtime_status(
            configured=self.is_configured,
            connected=self._connected,
            last_quote_at=_latest_quote_at(self._quotes),
        )

    async def start(self) -> None:
        if not self.is_configured or self._task is not None:
            return
        self._stop_requested = False
        self._task = asyncio.create_task(self._run(), name="kr-realtime-stream")

    async def stop(self) -> None:
        self._stop_requested = True
        if self._task is None:
            return
        self._task.cancel()
        with suppress(asyncio.CancelledError):
            await self._task
        self._task = None
        self._connected = False

    async def stream(self, request: Request) -> AsyncIterator[str]:
        queue: asyncio.Queue[Tuple[str, Dict[str, Any]]] = asyncio.Queue()
        self._listeners.add(queue)
        try:
            yield _format_sse(
                "snapshot",
                {
                    "quotes": list(self.snapshot().values()),
                    "status": self.status(),
                },
            )
            while True:
                if await request.is_disconnected():
                    break
                try:
                    event_name, payload = await asyncio.wait_for(queue.get(), timeout=15.0)
                except asyncio.TimeoutError:
                    yield _format_sse("ping", {"status": self.status()})
                    continue
                yield _format_sse(event_name, payload)
        finally:
            self._listeners.discard(queue)

    @property
    def is_configured(self) -> bool:
        return bool(
            self.settings.kis_app_key
            and self.settings.kis_app_secret
            and self.settings.kis_ws_url
        )

    async def _run(self) -> None:
        while not self._stop_requested:
            try:
                self.client.issue_access_token()
                approval_key = self.client.issue_approval_key()
                await self._connect_and_stream(approval_key)
            except asyncio.CancelledError:
                raise
            except Exception:  # pragma: no cover - exercised by runtime smoke, not unit tests
                logger.exception("KR realtime websocket loop failed")
                self._connected = False
                await self._broadcast("status", self.status())
                if self._stop_requested:
                    break
                await asyncio.sleep(self.reconnect_delay)

    async def _connect_and_stream(self, approval_key: str) -> None:
        import websockets

        ws_url = f"{self.settings.kis_ws_url.rstrip('/')}/tryitout"
        async with websockets.connect(ws_url, ping_interval=20, ping_timeout=20) as websocket:
            self._connected = True
            await self._broadcast("status", self.status())
            for symbol in self.symbols:
                await websocket.send(json.dumps(_build_subscribe_message(approval_key, symbol)))

            async for raw in websocket:
                message = raw.decode() if isinstance(raw, bytes) else raw
                if message.startswith("0|"):
                    for quote in parse_realtime_trade_frame(message):
                        self._quotes[quote["ticker"]] = quote
                        await self._broadcast("quote", quote)
                        await self._broadcast("status", self.status())
                    continue
                if _is_pingpong(message):
                    await websocket.pong()

    async def _broadcast(self, event_name: str, payload: Dict[str, Any]) -> None:
        stale = []
        for listener in self._listeners:
            try:
                listener.put_nowait((event_name, payload))
            except asyncio.QueueFull:  # pragma: no cover - default queues are unbounded
                stale.append(listener)
        for listener in stale:
            self._listeners.discard(listener)


class NullKrRealtimeService:
    def snapshot(self) -> Dict[str, Dict[str, Any]]:
        return {}

    def status(self) -> Dict[str, Any]:
        return build_realtime_status(
            configured=False,
            connected=False,
            last_quote_at=None,
        )

    async def start(self) -> None:
        return None

    async def stop(self) -> None:
        return None

    async def stream(self, request: Request) -> AsyncIterator[str]:
        del request
        yield _format_sse("snapshot", {"quotes": [], "status": self.status()})


def build_realtime_status(
    configured: bool,
    connected: bool,
    last_quote_at: Optional[str],
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    current = _normalize_now(now)
    market_phase = _market_phase(current)
    stale = _is_stale(last_quote_at, current, market_phase)

    if not configured:
        key = "disabled"
        label = "비활성"
        message = "KIS 인증값이 없어 KR 실시간을 비활성화했습니다."
    elif market_phase == "weekend":
        key = "weekend"
        label = "주말 대기"
        message = "주말이라 KR 실시간 체결이 들어오지 않습니다."
    elif market_phase == "after_hours":
        key = "after_hours"
        label = "장외 대기"
        message = "국내 장이 닫혀 있어 마지막 스냅샷만 표시합니다."
    elif connected and stale:
        key = "stale"
        label = "체결 대기"
        message = "연결은 살아 있지만 최근 체결 반영이 늦어지고 있습니다."
    elif connected:
        key = "live"
        label = "연결중"
        message = "KR 실시간 연결이 살아 있습니다."
    else:
        key = "connecting"
        label = "연결 대기"
        message = "KIS 연결을 재시도하고 있습니다."

    return {
        "key": key,
        "label": label,
        "message": message,
        "configured": configured,
        "connected": connected,
        "market_phase": market_phase,
        "stale": stale,
        "last_quote_at": last_quote_at,
    }


def _build_subscribe_message(approval_key: str, symbol: str) -> Dict[str, Any]:
    return {
        "header": {
            "approval_key": approval_key,
            "content-type": "utf-8",
            "custtype": "P",
            "tr_type": "1",
        },
        "body": {
            "input": {
                "tr_id": "H0STCNT0",
                "tr_key": symbol,
            }
        },
    }


def _format_sse(event_name: str, payload: Dict[str, Any]) -> str:
    return f"event: {event_name}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _is_pingpong(message: str) -> bool:
    if not message.startswith("{"):
        return False
    try:
        payload = json.loads(message)
    except json.JSONDecodeError:
        return False
    return payload.get("header", {}).get("tr_id") == "PINGPONG"


def _latest_quote_at(quotes: Dict[str, Dict[str, Any]]) -> Optional[str]:
    timestamps = [quote.get("observed_at") for quote in quotes.values() if quote.get("observed_at")]
    if not timestamps:
        return None
    return max(timestamps)


def _normalize_now(now: Optional[datetime]) -> datetime:
    current = now or datetime.now(KST)
    if current.tzinfo is None:
        return current.replace(tzinfo=KST)
    return current.astimezone(KST)


def _market_phase(now: datetime) -> str:
    if now.weekday() >= 5:
        return "weekend"
    current_time = now.timetz().replace(tzinfo=None)
    if KRX_OPEN <= current_time <= KRX_CLOSE:
        return "market_hours"
    return "after_hours"


def _is_stale(last_quote_at: Optional[str], now: datetime, market_phase: str) -> bool:
    if market_phase != "market_hours":
        return False
    if not last_quote_at:
        return True

    quote_time = datetime.fromisoformat(last_quote_at)
    if quote_time.tzinfo is None:
        quote_time = quote_time.replace(tzinfo=KST)
    else:
        quote_time = quote_time.astimezone(KST)
    return (now - quote_time).total_seconds() > STALE_AFTER_SECONDS
