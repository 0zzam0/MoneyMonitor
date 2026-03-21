from typing import List

from sqlalchemy.orm import Session

from app.db.models.asset import Asset
from app.services.bootstrap_seed import seed_assets


def list_assets(session: Session) -> List[Asset]:
    assets = session.query(Asset).order_by(Asset.ticker.asc()).all()
    if assets:
        return assets

    seed_assets(session)
    return session.query(Asset).order_by(Asset.ticker.asc()).all()
