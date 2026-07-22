"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-07-22
"""
from alembic import op
import sqlalchemy as sa


revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "technicians",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("matricule", sa.String(20), unique=True, nullable=False, index=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="technician"),
    )

    op.create_table(
        "assets",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("tag", sa.String(20), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("location", sa.String(200), nullable=False),
        sa.Column("criticality", sa.String(10), nullable=False),
        sa.Column("thresholds", sa.JSON(), nullable=False),
    )

    op.create_table(
        "rounds",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("technician_id", sa.Integer(), nullable=True),
        sa.Column("technician_name", sa.String(100), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("load", sa.Float(), nullable=False),
        sa.Column("duration_min", sa.Float(), nullable=True),
    )

    op.create_table(
        "round_assets",
        sa.Column("round_id", sa.String(20), primary_key=True),
        sa.Column("asset_id", sa.String(20), primary_key=True),
        sa.Column("covered", sa.Boolean(), default=False),
    )

    op.create_table(
        "readings",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("asset_id", sa.String(20), nullable=False, index=True),
        sa.Column("round_id", sa.String(20), nullable=False, index=True),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("value", sa.Float(), nullable=True),
        sa.Column("value_text", sa.String(50), nullable=True),
        sa.Column("unit", sa.String(10), nullable=True),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("load", sa.Float(), nullable=True),
        sa.Column("is_error", sa.String(10), nullable=True),
    )

    op.create_table(
        "anomalies",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("reading_id", sa.String(20), nullable=False, index=True),
        sa.Column("asset_id", sa.String(20), nullable=False, index=True),
        sa.Column("round_id", sa.String(20), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("value", sa.Float(), nullable=True),
        sa.Column("severity", sa.String(10), nullable=False),
        sa.Column("rule", sa.String(200), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("anomalies")
    op.drop_table("readings")
    op.drop_table("round_assets")
    op.drop_table("rounds")
    op.drop_table("assets")
    op.drop_table("technicians")
