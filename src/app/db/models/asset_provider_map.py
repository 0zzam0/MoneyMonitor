from __future__ import annotations

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AssetProviderMap(Base):
    __tablename__ = "asset_provider_maps"
    __table_args__ = (
        UniqueConstraint("asset_id", "provider", "provider_kind", name="uq_asset_provider_kind"),
        UniqueConstraint(
            "provider",
            "provider_symbol",
            "provider_kind",
            name="uq_provider_symbol_kind",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)
    provider: Mapped[str] = mapped_column(String(32), index=True)
    provider_symbol: Mapped[str] = mapped_column(String(64), index=True)
    provider_kind: Mapped[str] = mapped_column(String(32), default="market", index=True)

    asset = relationship("Asset", back_populates="provider_maps")
