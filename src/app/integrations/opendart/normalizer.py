from typing import Any, Dict


def normalize_company_profile(corp_code: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "corp_code": corp_code,
        "corp_name": payload.get("corp_name") or payload.get("stock_name") or corp_code,
        "stock_code": payload.get("stock_code"),
        "corp_cls": payload.get("corp_cls"),
        "ceo_nm": payload.get("ceo_nm"),
        "source": "opendart",
    }
