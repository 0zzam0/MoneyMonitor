from dataclasses import dataclass
from typing import Any, Iterable, List, Sequence


@dataclass(frozen=True)
class DerivedSignal:
    signal_type: str
    direction: str
    strength: float
    confidence: float
    horizon: str
    rationale: str


def _build_signal(
    signal_type: str,
    direction: str,
    strength: float,
    confidence: float,
    horizon: str,
    rationale: str,
) -> DerivedSignal:
    return DerivedSignal(
        signal_type=signal_type,
        direction=direction,
        strength=strength,
        confidence=confidence,
        horizon=horizon,
        rationale=rationale,
    )


def build_signals_for_event(
    event: dict[str, Any],
    rules: Sequence[dict[str, Any]],
) -> List[dict[str, Any]]:
    region = event.get("region", "")
    severity = float(event.get("severity", 0.0) or 0.0)
    tags = set(event.get("tags", []) or [])

    signals = list(_signals_from_rules(region, tags, severity, rules))

    if region == "MiddleEast" and "oil" in tags:
        signals.append(
            _build_signal(
                signal_type="oil_shock",
                direction="up",
                strength=max(severity, 0.7),
                confidence=0.8,
                horizon="intraday",
                rationale="Middle East oil-linked event implies supply risk.",
            )
        )

    if event.get("category") == "geopolitics" and {"conflict", "sanctions", "oil"} & tags:
        signals.append(
            _build_signal(
                signal_type="risk_off",
                direction="down",
                strength=max(severity, 0.6),
                confidence=0.75,
                horizon="intraday",
                rationale="Geopolitical stress implies near-term risk aversion.",
            )
        )

    return [_dedupe_key(signal) for signal in _dedupe(signals)]


def build_signals_for_macro_observation(observation: dict[str, Any]) -> List[dict[str, Any]]:
    tags = set(observation.get("tags", []) or [])
    value = float(observation.get("value", 0.0) or 0.0)
    previous_value = float(observation.get("previous_value", 0.0) or 0.0)

    signals: List[DerivedSignal] = []

    cpi_surprise = "cpi_surprise_up" in tags
    cpi_accelerating = observation.get("series_code") == "CPIAUCSL" and value > previous_value

    if cpi_surprise or cpi_accelerating:
        signals.extend(
            [
                _build_signal(
                    "usd_bullish",
                    "up",
                    0.8,
                    0.8,
                    "1w",
                    "Higher inflation supports USD.",
                ),
                _build_signal(
                    "risk_off",
                    "down",
                    0.6,
                    0.7,
                    "1w",
                    "Inflation surprise pressures risk assets.",
                ),
            ]
        )

    if observation.get("series_code") == "UNRATE" and value > previous_value:
        signals.extend(
            [
                _build_signal(
                    "growth_slowdown",
                    "down",
                    0.7,
                    0.8,
                    "1m",
                    "Higher unemployment implies slower growth.",
                ),
                _build_signal(
                    "bond_bullish",
                    "up",
                    0.5,
                    0.7,
                    "1m",
                    "Growth slowdown can support duration.",
                ),
            ]
        )

    return [_dedupe_key(signal) for signal in _dedupe(signals)]


def _signals_from_rules(
    region: str,
    tags: Iterable[str],
    severity: float,
    rules: Sequence[dict[str, Any]],
) -> Iterable[DerivedSignal]:
    for rule in rules:
        trigger_type = rule.get("trigger_type")
        trigger_key = rule.get("trigger_key")
        if trigger_type == "tag" and trigger_key in tags:
            yield _build_signal(
                signal_type=rule["signal_type"],
                direction=rule["expected_direction"],
                strength=max(float(rule["weight"]), severity),
                confidence=0.7,
                horizon=rule["horizon"],
                rationale="Derived from configured tag rule.",
            )
        if trigger_type == "region_tag":
            rule_region, _, rule_tag = str(trigger_key).partition(":")
            if rule_region == region and rule_tag in tags:
                yield _build_signal(
                    signal_type=rule["signal_type"],
                    direction=rule["expected_direction"],
                    strength=max(float(rule["weight"]), severity),
                    confidence=0.75,
                    horizon=rule["horizon"],
                    rationale="Derived from configured region/tag rule.",
                )


def _dedupe(signals: Sequence[DerivedSignal]) -> List[DerivedSignal]:
    seen: set[tuple[str, str, str]] = set()
    deduped: List[DerivedSignal] = []
    for signal in signals:
        key = (signal.signal_type, signal.direction, signal.horizon)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(signal)
    return deduped


def _dedupe_key(signal: DerivedSignal) -> dict[str, Any]:
    return {
        "signal_type": signal.signal_type,
        "direction": signal.direction,
        "strength": signal.strength,
        "confidence": signal.confidence,
        "horizon": signal.horizon,
        "rationale": signal.rationale,
    }
