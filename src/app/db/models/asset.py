from typing import List, Optional

from sqlalchemy import JSON, Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(128))
    asset_type: Mapped[str] = mapped_column(String(32), index=True)
    region: Mapped[str] = mapped_column(String(32), index=True)
    currency: Mapped[str] = mapped_column(String(16))
    safe_haven: Mapped[bool] = mapped_column(Boolean, default=False)
    risk_asset: Mapped[bool] = mapped_column(Boolean, default=False)
    inflation_hedge: Mapped[bool] = mapped_column(Boolean, default=False)
    data_source: Mapped[str] = mapped_column(String(32))
    country: Mapped[Optional[str]] = mapped_column(String(16), nullable=True, index=True)
    theme: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    vehicle: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    sensitivity_tags: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    learning_label: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reference_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    market_observations = relationship("MarketObservation", back_populates="asset")
    scenario_items = relationship("PortfolioScenarioItem", back_populates="asset")
    provider_maps = relationship(
        "AssetProviderMap",
        back_populates="asset",
        cascade="all, delete-orphan",
    )
