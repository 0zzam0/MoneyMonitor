from collections import Counter
from typing import Any, Dict, List, Mapping, Optional

from sqlalchemy.orm import Session

from app.services.event_data import list_recent_events
from app.services.kr_realtime import build_realtime_status
from app.services.market_data import list_dashboard_assets
from app.services.signal_data import list_recent_signals

INTERPRETATION_MAP = {
    "risk_off": {"label": "위험회피", "tone": "caution"},
    "usd_bullish": {"label": "달러 강세", "tone": "watch"},
    "oil_shock": {"label": "유가 민감", "tone": "watch"},
    "growth_slowdown": {"label": "경기 둔화", "tone": "caution"},
    "bond_bullish": {"label": "채권 관심", "tone": "watch"},
}

SIGNAL_TO_ASSET_TAG = {
    "risk_off": "risk_off",
    "usd_bullish": "usd_bullish",
    "oil_shock": "oil_sensitivity",
    "growth_slowdown": "kr_equity_caution",
    "bond_bullish": "bond_watch",
}


def get_dashboard_overview(
    session: Session,
    live_quotes: Optional[Mapping[str, dict]] = None,
    realtime_status: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    assets = list_dashboard_assets(session, live_quotes=live_quotes)
    events = list_recent_events(session)[:5]
    signals = list_recent_signals(session)[:10]

    interpretation_tags = _build_interpretation_tags(signals)
    headline_cards = _build_headline_cards(events, interpretation_tags, assets)
    affected_assets = _build_affected_assets(assets, interpretation_tags)

    return {
        "headline_cards": headline_cards,
        "interpretation_tags": interpretation_tags,
        "affected_assets": affected_assets,
        "market_board": {
            "KR": [asset for asset in assets if asset["country"] == "KR"][:8],
            "US": [asset for asset in assets if asset["country"] == "US"][:8],
        },
        "realtime_status": dict(
            realtime_status or build_realtime_status(False, False, None)
        ),
        "refresh_actions": [
            {"job_name": "fetch_market_us", "label": "미국 시세 새로고침"},
            {"job_name": "fetch_market_kr", "label": "국내 시세 새로고침"},
            {"job_name": "fetch_macro", "label": "거시 데이터 새로고침"},
            {"job_name": "fetch_news", "label": "이벤트 새로고침"},
            {"job_name": "refresh_signals", "label": "시그널 재계산"},
        ],
    }


def _build_interpretation_tags(signals: List[dict]) -> List[dict]:
    counts = Counter(signal["signal_type"] for signal in signals)
    tags = []
    for key, count in counts.items():
        config = INTERPRETATION_MAP.get(key)
        if config is None:
            continue
        tags.append({"key": key, "label": config["label"], "tone": config["tone"], "count": count})
    return sorted(tags, key=lambda value: (-value["count"], value["key"]))


def _build_headline_cards(
    events: List[dict],
    interpretation_tags: List[dict],
    assets: List[dict],
) -> List[dict]:
    cards = []
    tag_keys = [tag["key"] for tag in interpretation_tags]
    for event in events:
        cards.append(
            {
                "title": "오늘의 핵심 변화",
                "headline": event["title"],
                "why_it_matters": _build_why_it_matters(event, tag_keys),
                "affected_assets": [
                    asset["ticker"] for asset in _select_assets_for_event(assets, tag_keys)[:4]
                ],
                "confidence": event["severity"],
                "tags": tag_keys[:3],
                "occurred_at": event["occurred_at"],
                "source": event["source"],
            }
        )
    return cards


def _build_affected_assets(assets: List[dict], interpretation_tags: List[dict]) -> List[dict]:
    tag_keys = [tag["key"] for tag in interpretation_tags]
    return _select_assets_for_event(assets, tag_keys)[:6]


def _select_assets_for_event(assets: List[dict], interpretation_tags: List[str]) -> List[dict]:
    selected = []
    for asset in assets:
        sensitivity_tags = set(asset["sensitivity_tags"] or [])
        if any(SIGNAL_TO_ASSET_TAG.get(tag) in sensitivity_tags for tag in interpretation_tags):
            selected.append(asset)
    return selected


def _build_why_it_matters(event: dict, interpretation_tags: List[str]) -> str:
    tags = set(event.get("tags") or [])
    if {"oil", "conflict"} <= tags:
        return "중동 리스크는 유가와 안전자산, 변동성에 빠르게 영향을 줄 수 있습니다."
    if "inflation" in tags or "usd_bullish" in interpretation_tags:
        return "물가와 달러 흐름은 성장주와 환율 민감 자산에 직접적인 영향을 줍니다."
    if "risk_off" in interpretation_tags:
        return "위험회피 국면에서는 주식보다 달러, 금, 변동성이 먼저 반응할 수 있습니다."
    return "최근 이벤트와 시그널을 함께 보면 어떤 자산이 민감한지 빠르게 파악할 수 있습니다."
