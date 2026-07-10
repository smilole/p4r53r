"""Add unique constraint for telegram chat telegram_id.

Revision ID: 20260708_1101
Revises: 20260708_1100
Create Date: 2026-07-08 11:01:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "20260708_1101"
down_revision: str | None = "20260708_1100"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_telegram_chats_telegram_id",
        "telegram_chats",
        ["telegram_id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_telegram_chats_telegram_id",
        "telegram_chats",
        type_="unique",
    )
