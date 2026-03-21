from typing import Any, Dict, List


def normalize_articles(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    normalized: List[Dict[str, Any]] = []
    for article in payload.get("articles", []):
        title = article.get("title") or ""
        description = article.get("description") or ""
        text = " ".join(part for part in [title, description] if part).lower()

        tags = _derive_tags(text)
        category = _derive_category(tags)
        region = _derive_region(text, tags)

        normalized.append(
            {
                "external_id": article.get("url"),
                "title": title,
                "summary": description,
                "occurred_at": article.get("publishedAt"),
                "country": None,
                "region": region,
                "category": category,
                "severity": _derive_severity(tags),
                "source": "newsapi",
                "original_url": article.get("url"),
                "raw_text": description,
                "tags": tags,
            }
        )

    return normalized


def _derive_tags(text: str) -> List[str]:
    tag_map = {
        "cpi": "inflation",
        "inflation": "inflation",
        "fomc": "fed",
        "federal reserve": "fed",
        "tariff": "tariffs",
        "sanction": "sanctions",
        "oil": "oil",
        "crude": "oil",
        "middle east": "conflict",
        "conflict": "conflict",
        "china": "china",
        "slowdown": "growth_slowdown",
    }
    tags = {value for key, value in tag_map.items() if key in text}
    return sorted(tags)


def _derive_category(tags: List[str]) -> str:
    if "oil" in tags:
        return "energy"
    if "inflation" in tags or "fed" in tags:
        return "macro"
    if "conflict" in tags or "sanctions" in tags or "tariffs" in tags:
        return "geopolitics"
    return "news"


def _derive_region(text: str, tags: List[str]) -> str:
    lowered = text.lower()
    if "middle east" in lowered or ("conflict" in tags and "oil" in tags):
        return "MiddleEast"
    if "china" in lowered:
        return "CN"
    if "korea" in lowered:
        return "KR"
    if "federal reserve" in lowered or "u.s." in lowered or "us " in lowered:
        return "US"
    return "Global"


def _derive_severity(tags: List[str]) -> float:
    if "conflict" in tags and "oil" in tags:
        return 0.9
    if "sanctions" in tags or "tariffs" in tags:
        return 0.75
    if "inflation" in tags or "fed" in tags:
        return 0.65
    return 0.4
