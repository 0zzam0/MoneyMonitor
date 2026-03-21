"""initial schema

Revision ID: 20260308_0001
Revises:
Create Date: 2026-03-08 00:00:00
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "20260308_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "assets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ticker", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("asset_type", sa.String(length=32), nullable=False),
        sa.Column("region", sa.String(length=32), nullable=False),
        sa.Column("currency", sa.String(length=16), nullable=False),
        sa.Column("safe_haven", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("risk_asset", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("inflation_hedge", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("data_source", sa.String(length=32), nullable=False),
        sa.UniqueConstraint("ticker"),
    )
    op.create_index("ix_assets_ticker", "assets", ["ticker"])
    op.create_index("ix_assets_asset_type", "assets", ["asset_type"])
    op.create_index("ix_assets_region", "assets", ["region"])

    op.create_table(
        "macro_observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("series_code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("region", sa.String(length=32), nullable=False),
        sa.Column("observed_at", sa.Date(), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=False),
        sa.Column("frequency", sa.String(length=16), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.UniqueConstraint("series_code", "observed_at", name="uq_macro_series_observed_at"),
    )
    op.create_index("ix_macro_observations_series_code", "macro_observations", ["series_code"])
    op.create_index("ix_macro_observations_region", "macro_observations", ["region"])
    op.create_index("ix_macro_observations_observed_at", "macro_observations", ["observed_at"])

    op.create_table(
        "events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("external_id", sa.String(length=128), nullable=True),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("country", sa.String(length=64), nullable=True),
        sa.Column("region", sa.String(length=32), nullable=False),
        sa.Column("lat", sa.Float(), nullable=True),
        sa.Column("lon", sa.Float(), nullable=True),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("severity", sa.Float(), nullable=False, server_default="0"),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("original_url", sa.String(length=1024), nullable=True),
        sa.Column("raw_text", sa.Text(), nullable=True),
        sa.Column("tags", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.UniqueConstraint("source", "original_url", name="uq_event_source_url"),
    )
    op.create_index("ix_events_external_id", "events", ["external_id"])
    op.create_index("ix_events_occurred_at", "events", ["occurred_at"])
    op.create_index("ix_events_region", "events", ["region"])
    op.create_index("ix_events_category", "events", ["category"])
    op.create_index("ix_events_source", "events", ["source"])

    op.create_table(
        "signal_rules",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("rule_code", sa.String(length=64), nullable=False),
        sa.Column("trigger_type", sa.String(length=32), nullable=False),
        sa.Column("trigger_key", sa.String(length=128), nullable=False),
        sa.Column("signal_type", sa.String(length=64), nullable=False),
        sa.Column("asset_ticker", sa.String(length=32), nullable=False),
        sa.Column("expected_direction", sa.String(length=16), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("horizon", sa.String(length=16), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("rule_code", name="uq_signal_rule_code"),
    )
    op.create_index("ix_signal_rules_rule_code", "signal_rules", ["rule_code"])
    op.create_index("ix_signal_rules_trigger_type", "signal_rules", ["trigger_type"])
    op.create_index("ix_signal_rules_trigger_key", "signal_rules", ["trigger_key"])
    op.create_index("ix_signal_rules_signal_type", "signal_rules", ["signal_type"])
    op.create_index("ix_signal_rules_asset_ticker", "signal_rules", ["asset_ticker"])

    op.create_table(
        "portfolio_scenarios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_portfolio_scenarios_created_at", "portfolio_scenarios", ["created_at"])

    op.create_table(
        "market_observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("asset_id", sa.Integer(), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("open", sa.Float(), nullable=True),
        sa.Column("high", sa.Float(), nullable=True),
        sa.Column("low", sa.Float(), nullable=True),
        sa.Column("close", sa.Float(), nullable=True),
        sa.Column("adjusted_close", sa.Float(), nullable=True),
        sa.Column("volume", sa.Float(), nullable=True),
        sa.Column("change_percent", sa.Float(), nullable=True),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.UniqueConstraint("asset_id", "observed_at", name="uq_market_asset_observed_at"),
    )
    op.create_index("ix_market_observations_asset_id", "market_observations", ["asset_id"])
    op.create_index("ix_market_observations_observed_at", "market_observations", ["observed_at"])

    op.create_table(
        "signals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("event_id", sa.Integer(), sa.ForeignKey("events.id"), nullable=True),
        sa.Column("signal_type", sa.String(length=64), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("horizon", sa.String(length=16), nullable=False),
        sa.Column("direction", sa.String(length=16), nullable=False),
        sa.Column("strength", sa.Float(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_signals_event_id", "signals", ["event_id"])
    op.create_index("ix_signals_signal_type", "signals", ["signal_type"])
    op.create_index("ix_signals_horizon", "signals", ["horizon"])
    op.create_index("ix_signals_generated_at", "signals", ["generated_at"])

    op.create_table(
        "portfolio_scenario_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("scenario_id", sa.Integer(), sa.ForeignKey("portfolio_scenarios.id"), nullable=False),
        sa.Column("asset_id", sa.Integer(), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.UniqueConstraint("scenario_id", "asset_id", name="uq_scenario_asset"),
    )
    op.create_index("ix_portfolio_scenario_items_scenario_id", "portfolio_scenario_items", ["scenario_id"])
    op.create_index("ix_portfolio_scenario_items_asset_id", "portfolio_scenario_items", ["asset_id"])


def downgrade() -> None:
    op.drop_index("ix_portfolio_scenario_items_asset_id", table_name="portfolio_scenario_items")
    op.drop_index("ix_portfolio_scenario_items_scenario_id", table_name="portfolio_scenario_items")
    op.drop_table("portfolio_scenario_items")

    op.drop_index("ix_signals_generated_at", table_name="signals")
    op.drop_index("ix_signals_horizon", table_name="signals")
    op.drop_index("ix_signals_signal_type", table_name="signals")
    op.drop_index("ix_signals_event_id", table_name="signals")
    op.drop_table("signals")

    op.drop_index("ix_market_observations_observed_at", table_name="market_observations")
    op.drop_index("ix_market_observations_asset_id", table_name="market_observations")
    op.drop_table("market_observations")

    op.drop_index("ix_portfolio_scenarios_created_at", table_name="portfolio_scenarios")
    op.drop_table("portfolio_scenarios")

    op.drop_index("ix_signal_rules_asset_ticker", table_name="signal_rules")
    op.drop_index("ix_signal_rules_signal_type", table_name="signal_rules")
    op.drop_index("ix_signal_rules_trigger_key", table_name="signal_rules")
    op.drop_index("ix_signal_rules_trigger_type", table_name="signal_rules")
    op.drop_index("ix_signal_rules_rule_code", table_name="signal_rules")
    op.drop_table("signal_rules")

    op.drop_index("ix_events_source", table_name="events")
    op.drop_index("ix_events_category", table_name="events")
    op.drop_index("ix_events_region", table_name="events")
    op.drop_index("ix_events_occurred_at", table_name="events")
    op.drop_index("ix_events_external_id", table_name="events")
    op.drop_table("events")

    op.drop_index("ix_macro_observations_observed_at", table_name="macro_observations")
    op.drop_index("ix_macro_observations_region", table_name="macro_observations")
    op.drop_index("ix_macro_observations_series_code", table_name="macro_observations")
    op.drop_table("macro_observations")

    op.drop_index("ix_assets_region", table_name="assets")
    op.drop_index("ix_assets_asset_type", table_name="assets")
    op.drop_index("ix_assets_ticker", table_name="assets")
    op.drop_table("assets")
