from typing import List, Optional

from pydantic import BaseModel


class AssetResponse(BaseModel):
    ticker: str
    name: str
    asset_type: str
    region: str
    currency: str
    safe_haven: bool
    risk_asset: bool
    inflation_hedge: bool
    data_source: str
    country: Optional[str] = None
    theme: Optional[str] = None
    vehicle: Optional[str] = None
    sensitivity_tags: Optional[List[str]] = None
    learning_label: Optional[str] = None
