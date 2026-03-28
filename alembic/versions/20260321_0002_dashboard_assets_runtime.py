"""dashboard asset metadata and provider mapping

Revision ID: 20260321_0002
Revises: 20260308_0001
Create Date: 2026-03-21 00:00:00
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20260321_0002"
down_revision = "20260308_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("assets", sa.Column("country", sa.String(length=16), nullable=True))
    op.add_column("assets", sa.Column("theme", sa.String(length=32), nullable=True))
    op.add_column("assets", sa.Column("vehicle", sa.String(length=32), nullable=True))
    op.add_column("assets", sa.Column("sensitivity_tags", sa.JSON(), nullable=True))
    op.add_column("assets", sa.Column("learning_label", sa.Text(), nullable=True))
    op.add_column("assets", sa.Column("reference_metadata", sa.JSON(), nullable=True))
    op.create_index("ix_assets_country", "assets", ["country"])
    op.create_index("ix_assets_theme", "assets", ["theme"])
    op.create_index("ix_assets_vehicle", "assets", ["vehicle"])

    op.create_table(
        "asset_provider_maps",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("asset_id", sa.Integer(), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("provider_symbol", sa.String(length=64), nullable=False),
        sa.Column("provider_kind", sa.String(length=32), nullable=False, server_default="market"),
        sa.UniqueConstraint("asset_id", "provider", "provider_kind", name="uq_asset_provider_kind"),
        sa.UniqueConstraint(
            "provider",
            "provider_symbol",
            "provider_kind",
            name="uq_provider_symbol_kind",
        ),
    )
    op.create_index("ix_asset_provider_maps_asset_id", "asset_provider_maps", ["asset_id"])
    op.create_index("ix_asset_provider_maps_provider", "asset_provider_maps", ["provider"])
    op.create_index(
        "ix_asset_provider_maps_provider_symbol",
        "asset_provider_maps",
        ["provider_symbol"],
    )
    op.create_index(
        "ix_asset_provider_maps_provider_kind",
        "asset_provider_maps",
        ["provider_kind"],
    )


def downgrade() -> None:
    op.drop_index("ix_asset_provider_maps_provider_kind", table_name="asset_provider_maps")
    op.drop_index("ix_asset_provider_maps_provider_symbol", table_name="asset_provider_maps")
    op.drop_index("ix_asset_provider_maps_provider", table_name="asset_provider_maps")
    op.drop_index("ix_asset_provider_maps_asset_id", table_name="asset_provider_maps")
    op.drop_table("asset_provider_maps")

    op.drop_index("ix_assets_vehicle", table_name="assets")
    op.drop_index("ix_assets_theme", table_name="assets")
    op.drop_index("ix_assets_country", table_name="assets")
    op.drop_column("assets", "reference_metadata")
    op.drop_column("assets", "learning_label")
    op.drop_column("assets", "sensitivity_tags")
    op.drop_column("assets", "vehicle")
    op.drop_column("assets", "theme")
    op.drop_column("assets", "country")
