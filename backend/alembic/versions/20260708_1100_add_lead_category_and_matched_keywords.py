"""Add lead category and matched keywords.

Revision ID: 20260708_1100
Revises: 20260708_1015
Create Date: 2026-07-08 11:00:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "20260708_1100"
down_revision: str | None = "20260708_1015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "leads",
        sa.Column("category", sa.String(length=50), nullable=True),
    )
    op.create_index(op.f("ix_leads_category"), "leads", ["category"], unique=False)
    op.add_column(
        "leads",
        sa.Column(
            "matched_keywords",
            sa.JSON(),
            server_default=sa.text("'[]'::json"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("leads", "matched_keywords")
    op.drop_index(op.f("ix_leads_category"), table_name="leads")
    op.drop_column("leads", "category")
