from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class MarketObservation(Base):
    __tablename__ = "market_observations"
    __table_args__ = (
        UniqueConstraint("asset_id", "observed_at", name="uq_market_asset_observed_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    open: Mapped[Optional[float]]
    high: Mapped[Optional[float]]
    low: Mapped[Optional[float]]
    close: Mapped[Optional[float]]
    adjusted_close: Mapped[Optional[float]]
    volume: Mapped[Optional[float]]
    change_percent: Mapped[Optional[float]]
    source: Mapped[str] = mapped_column(String(32))

    asset = relationship("Asset", back_populates="market_observations")
