from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models.asset import Asset
from app.db.models.asset_provider_map import AssetProviderMap
from app.integrations.opendart.client import OpenDartClient
from app.integrations.opendart.normalizer import normalize_company_profile


def refresh_reference_data(
    session: Session,
    client: Optional[OpenDartClient] = None,
) -> int:
    settings = get_settings()
    active_client = client or OpenDartClient(api_key=settings.opendart_api_key)
    mappings: List[AssetProviderMap] = (
        session.query(AssetProviderMap)
        .filter(
            AssetProviderMap.provider == "opendart",
            AssetProviderMap.provider_kind == "reference",
        )
        .all()
    )

    updated = 0
    for mapping in mappings:
        payload = normalize_company_profile(
            mapping.provider_symbol,
            active_client.fetch_company_profile(mapping.provider_symbol),
        )
        asset = session.query(Asset).filter(Asset.id == mapping.asset_id).one()
        asset.reference_metadata = {
            **(asset.reference_metadata or {}),
            **payload,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        updated += 1

    session.commit()
    return updated
