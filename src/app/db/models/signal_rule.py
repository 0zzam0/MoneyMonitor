from sqlalchemy import Boolean, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SignalRule(Base):
    __tablename__ = "signal_rules"
    __table_args__ = (UniqueConstraint("rule_code", name="uq_signal_rule_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    rule_code: Mapped[str] = mapped_column(String(64), index=True)
    trigger_type: Mapped[str] = mapped_column(String(32), index=True)
    trigger_key: Mapped[str] = mapped_column(String(128), index=True)
    signal_type: Mapped[str] = mapped_column(String(64), index=True)
    asset_ticker: Mapped[str] = mapped_column(String(32), index=True)
    expected_direction: Mapped[str] = mapped_column(String(16))
    weight: Mapped[float]
    horizon: Mapped[str] = mapped_column(String(16))
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
