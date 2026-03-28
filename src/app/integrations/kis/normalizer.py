from datetime import datetime
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")
REALTIME_TRADE_COLUMNS = [
    "MKSC_SHRN_ISCD",
    "STCK_CNTG_HOUR",
    "STCK_PRPR",
    "PRDY_VRSS_SIGN",
    "PRDY_VRSS",
    "PRDY_CTRT",
    "WGHN_AVRG_STCK_PRC",
    "STCK_OPRC",
    "STCK_HGPR",
    "STCK_LWPR",
    "ASKP1",
    "BIDP1",
    "CNTG_VOL",
    "ACML_VOL",
    "ACML_TR_PBMN",
    "SELN_CNTG_CSNU",
    "SHNU_CNTG_CSNU",
    "NTBY_CNTG_CSNU",
    "CTTR",
    "SELN_CNTG_SMTN",
    "SHNU_CNTG_SMTN",
    "CCLD_DVSN",
    "SHNU_RATE",
    "PRDY_VOL_VRSS_ACML_VOL_RATE",
    "OPRC_HOUR",
    "OPRC_VRSS_PRPR_SIGN",
    "OPRC_VRSS_PRPR",
    "HGPR_HOUR",
    "HGPR_VRSS_PRPR_SIGN",
    "HGPR_VRSS_PRPR",
    "LWPR_HOUR",
    "LWPR_VRSS_PRPR_SIGN",
    "LWPR_VRSS_PRPR",
    "BSOP_DATE",
    "NEW_MKOP_CLS_CODE",
    "TRHT_YN",
    "ASKP_RSQN1",
    "BIDP_RSQN1",
    "TOTAL_ASKP_RSQN",
    "TOTAL_BIDP_RSQN",
    "VOL_TNRT",
    "PRDY_SMNS_HOUR_ACML_VOL",
    "PRDY_SMNS_HOUR_ACML_VOL_RATE",
    "HOUR_CLS_CODE",
    "MRKT_TRTM_CLS_CODE",
    "VI_STND_PRC",
]


def normalize_domestic_quote(symbol: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    output = payload.get("output", {})
    observed_at = payload.get("timestamp") or datetime.utcnow().replace(microsecond=0).isoformat()

    return {
        "ticker": symbol,
        "observed_at": observed_at,
        "open": float(output.get("stck_oprc") or 0.0),
        "high": float(output.get("stck_hgpr") or 0.0),
        "low": float(output.get("stck_lwpr") or 0.0),
        "close": float(output.get("stck_prpr") or 0.0),
        "adjusted_close": float(output.get("stck_prpr") or 0.0),
        "volume": float(output.get("acml_vol") or 0.0),
        "change_percent": float(output.get("prdy_ctrt") or 0.0),
        "source": "kis",
    }


def normalize_realtime_trade(payload: Dict[str, Any]) -> Dict[str, Any]:
    observed_at = _trade_observed_at(
        trade_date=payload.get("BSOP_DATE"),
        trade_time=payload.get("STCK_CNTG_HOUR"),
    )
    return {
        "ticker": payload.get("MKSC_SHRN_ISCD") or "",
        "observed_at": observed_at,
        "open": None,
        "high": None,
        "low": None,
        "close": float(payload.get("STCK_PRPR") or 0.0),
        "adjusted_close": float(payload.get("STCK_PRPR") or 0.0),
        "volume": float(payload.get("CNTG_VOL") or 0.0),
        "change_percent": float(payload.get("PRDY_CTRT") or 0.0),
        "source": "kis",
    }


def parse_realtime_trade_frame(raw: str) -> List[Dict[str, Any]]:
    if not raw.startswith("0|"):
        return []

    parts = raw.split("|", 3)
    if len(parts) < 4 or parts[1] != "H0STCNT0":
        return []

    values = parts[3].split("^")
    width = len(REALTIME_TRADE_COLUMNS)
    rows = []
    for start in range(0, len(values), width):
        chunk = values[start : start + width]
        if len(chunk) < width:
            continue
        rows.append(normalize_realtime_trade(dict(zip(REALTIME_TRADE_COLUMNS, chunk))))
    return rows


def _trade_observed_at(trade_date: Any, trade_time: Any) -> str:
    date_value = str(trade_date or datetime.now(KST).strftime("%Y%m%d"))
    time_value = str(trade_time or "000000").zfill(6)
    observed_at = datetime.strptime(f"{date_value}{time_value}", "%Y%m%d%H%M%S").replace(tzinfo=KST)
    return observed_at.isoformat()
