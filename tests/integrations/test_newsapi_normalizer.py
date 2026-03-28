from app.integrations.newsapi.normalizer import normalize_articles


def test_normalize_articles_maps_event_shape(newsapi_payload) -> None:
    records = normalize_articles(newsapi_payload)

    assert records[0]["external_id"] is None
    assert records[0]["title"] == "Middle East conflict raises oil supply fears"
    assert records[0]["category"] == "energy"
    assert records[0]["region"] == "MiddleEast"
    assert "oil" in records[0]["tags"]
