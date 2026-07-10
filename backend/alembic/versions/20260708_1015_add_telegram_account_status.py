"""Add status column to telegram accounts.

Revision ID: 20260708_1015
Revises: 20260707_1732
Create Date: 2026-07-08 10:15:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "20260708_1015"
down_revision: str | None = "20260707_1732"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


TELEGRAM_ACCOUNT_STATUS = (
    "INACTIVE",
    "CONNECTING",
    "ACTIVE",
    "FLOOD_WAIT",
    "UNAUTHORIZED",
    "ERROR",
)


def upgrade() -> None:
    telegram_account_status = postgresql.ENUM(
        *TELEGRAM_ACCOUNT_STATUS,
        name="telegram_account_status",
    )
    telegram_account_status.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "telegram_accounts",
        sa.Column(
            "status",
            telegram_account_status,
            server_default=sa.text("'INACTIVE'"),
            nullable=False,
        ),
    )
    op.create_index(
        op.f("ix_telegram_accounts_status"),
        "telegram_accounts",
        ["status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_telegram_accounts_status"), table_name="telegram_accounts")
    op.drop_column("telegram_accounts", "status")
    postgresql.ENUM(name="telegram_account_status").drop(op.get_bind(), checkfirst=True)
