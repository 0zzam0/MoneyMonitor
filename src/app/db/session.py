from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache(maxsize=1)
def get_engine():
    settings = get_settings()
    return create_engine(settings.database_url, future=True)


@lru_cache(maxsize=1)
def get_session_factory():
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    from app.db.base import Base
    from app.db.models import (  # noqa: F401
        Asset,
        AssetProviderMap,
        Event,
        MacroObservation,
        MarketObservation,
        PortfolioScenario,
        PortfolioScenarioItem,
        Signal,
        SignalRule,
    )

    Base.metadata.create_all(bind=get_engine())


def get_db():
    db: Session = get_session_factory()()
    try:
        yield db
    finally:
        db.close()
