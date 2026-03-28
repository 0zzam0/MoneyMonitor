from datetime import datetime

from app.services.kr_realtime import build_realtime_status


def test_build_realtime_status_reports_weekend_wait_for_saturday() -> None:
    status = build_realtime_status(
        configured=True,
        connected=True,
        last_quote_at=None,
        now=datetime.fromisoformat("2026-03-28T10:00:00+09:00"),
    )

    assert status["key"] == "weekend"
    assert status["market_phase"] == "weekend"
    assert status["label"] == "주말 대기"
    assert "주말" in status["message"]


def test_build_realtime_status_marks_market_hours_connection_without_recent_quote_as_stale(
) -> None:
    status = build_realtime_status(
        configured=True,
        connected=True,
        last_quote_at="2026-03-27T09:00:00+09:00",
        now=datetime.fromisoformat("2026-03-27T09:20:00+09:00"),
    )

    assert status["key"] == "stale"
    assert status["stale"] is True
    assert status["market_phase"] == "market_hours"
