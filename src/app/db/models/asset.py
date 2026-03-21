from sqlalchemy import Boolean, String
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

    market_observations = relationship("MarketObservation", back_populates="asset")
    scenario_items = relationship("PortfolioScenarioItem", back_populates="asset")
