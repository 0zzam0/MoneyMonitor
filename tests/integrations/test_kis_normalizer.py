from app.integrations.kis.normalizer import normalize_domestic_quote, normalize_realtime_trade


def test_normalize_domestic_quote_maps_internal_shape(kis_quote_payload) -> None:
    record = normalize_domestic_quote("360750", kis_quote_payload)

    assert record["ticker"] == "360750"
    assert record["close"] == 15780.0
    assert record["change_percent"] == 1.28
    assert record["source"] == "kis"


def test_normalize_realtime_trade_maps_websocket_shape() -> None:
    record = normalize_realtime_trade(
        {
            "MKSC_SHRN_ISCD": "360750",
            "STCK_CNTG_HOUR": "093001",
            "STCK_PRPR": "15780",
            "PRDY_CTRT": "1.28",
            "CNTG_VOL": "1335",
            "BSOP_DATE": "20260322",
        }
    )

    assert record["ticker"] == "360750"
    assert record["close"] == 15780.0
    assert record["change_percent"] == 1.28
    assert record["volume"] == 1335.0
    assert record["observed_at"] == "2026-03-22T09:30:01+09:00"
    assert record["source"] == "kis"
