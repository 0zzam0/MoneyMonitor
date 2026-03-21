from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PortfolioScenario(Base):
    __tablename__ = "portfolio_scenarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)

    items = relationship(
        "PortfolioScenarioItem",
        back_populates="scenario",
        cascade="all, delete-orphan",
    )


class PortfolioScenarioItem(Base):
    __tablename__ = "portfolio_scenario_items"
    __table_args__ = (UniqueConstraint("scenario_id", "asset_id", name="uq_scenario_asset"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    scenario_id: Mapped[int] = mapped_column(ForeignKey("portfolio_scenarios.id"), index=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)
    weight: Mapped[float] = mapped_column(Float)

    scenario = relationship("PortfolioScenario", back_populates="items")
    asset = relationship("Asset", back_populates="scenario_items")
