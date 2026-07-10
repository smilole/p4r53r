"""Refactor lead generation domain.

Revision ID: 20260707_1732
Revises: 20260707_1309
Create Date: 2026-07-07 17:32:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "20260707_1732"
down_revision: str | None = "20260707_1309"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _upgrade_lead_status_enum() -> None:
    op.execute("DROP TYPE IF EXISTS lead_status_new")
    op.execute(
        "CREATE TYPE lead_status_new AS ENUM "
        "('NEW', 'VIEWED', 'REPLIED', 'IGNORED')"
    )
    op.execute("ALTER TABLE leads ALTER COLUMN status DROP DEFAULT")
    op.execute(
        """
        ALTER TABLE leads
        ALTER COLUMN status TYPE lead_status_new
        USING (
            CASE status::text
                WHEN 'IN_PROGRESS' THEN 'VIEWED'
                WHEN 'ANSWERED' THEN 'REPLIED'
                WHEN 'CLOSED' THEN 'IGNORED'
                ELSE 'NEW'
            END
        )::lead_status_new
        """
    )
    op.execute("DROP TYPE lead_status")
    op.execute("ALTER TYPE lead_status_new RENAME TO lead_status")
    op.execute("ALTER TABLE leads ALTER COLUMN status SET DEFAULT 'NEW'::lead_status")


def _downgrade_lead_status_enum() -> None:
    op.execute("DROP TYPE IF EXISTS lead_status_old")
    op.execute(
        "CREATE TYPE lead_status_old AS ENUM "
        "('NEW', 'IN_PROGRESS', 'ANSWERED', 'CLOSED')"
    )
    op.execute("ALTER TABLE leads ALTER COLUMN status DROP DEFAULT")
    op.execute(
        """
        ALTER TABLE leads
        ALTER COLUMN status TYPE lead_status_old
        USING (
            CASE status::text
                WHEN 'VIEWED' THEN 'IN_PROGRESS'
                WHEN 'REPLIED' THEN 'ANSWERED'
                WHEN 'IGNORED' THEN 'CLOSED'
                ELSE 'NEW'
            END
        )::lead_status_old
        """
    )
    op.execute("DROP TYPE lead_status")
    op.execute("ALTER TYPE lead_status_old RENAME TO lead_status")
    op.execute("ALTER TABLE leads ALTER COLUMN status SET DEFAULT 'NEW'::lead_status")


def upgrade() -> None:
    op.drop_index(op.f("ix_telegram_messages_is_deleted"), table_name="telegram_messages")
    op.drop_column("telegram_messages", "is_deleted")
    op.drop_column("telegram_messages", "sender_last_name")
    op.drop_column("telegram_messages", "sender_first_name")

    op.add_column(
        "leads",
        sa.Column("category", sa.String(length=50), server_default="seo", nullable=False),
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
    op.drop_index(op.f("ix_leads_is_archived"), table_name="leads")
    op.drop_index(op.f("ix_leads_telegram_message_id"), table_name="leads")
    op.drop_column("leads", "is_archived")
    op.drop_column("leads", "manager_note")
    op.drop_column("leads", "priority")
    op.execute("DROP TYPE IF EXISTS lead_priority")
    _upgrade_lead_status_enum()
    op.create_index(op.f("ix_leads_status"), "leads", ["status"], unique=False)
    op.alter_column(
        "leads",
        "category",
        existing_type=sa.String(length=50),
        server_default=None,
        existing_nullable=False,
    )

    op.drop_index(op.f("ix_replies_telegram_reply_message_id"), table_name="replies")
    op.drop_constraint(
        op.f("fk_replies_telegram_reply_message_id_telegram_messages"),
        "replies",
        type_="foreignkey",
    )
    op.drop_column("replies", "telegram_reply_message_id")
    op.add_column(
        "replies",
        sa.Column("is_sent", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_index(op.f("ix_replies_is_sent"), "replies", ["is_sent"], unique=False)
    op.alter_column(
        "replies",
        "sent_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=True,
    )


def downgrade() -> None:
    op.add_column(
        "replies",
        sa.Column("telegram_reply_message_id", sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        op.f("fk_replies_telegram_reply_message_id_telegram_messages"),
        "replies",
        "telegram_messages",
        ["telegram_reply_message_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        op.f("ix_replies_telegram_reply_message_id"),
        "replies",
        ["telegram_reply_message_id"],
        unique=False,
    )
    op.execute("UPDATE replies SET sent_at = now() WHERE sent_at IS NULL")
    op.alter_column(
        "replies",
        "sent_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=False,
    )
    op.drop_index(op.f("ix_replies_is_sent"), table_name="replies")
    op.drop_column("replies", "is_sent")

    op.drop_index(op.f("ix_leads_status"), table_name="leads")
    _downgrade_lead_status_enum()
    op.execute("CREATE TYPE lead_priority AS ENUM ('LOW', 'MEDIUM', 'HIGH')")
    op.add_column(
        "leads",
        sa.Column(
            "priority",
            postgresql.ENUM(
                "LOW",
                "MEDIUM",
                "HIGH",
                name="lead_priority",
                create_type=False,
            ),
            server_default="MEDIUM",
            nullable=False,
        ),
    )
    op.add_column(
        "leads",
        sa.Column("manager_note", sa.String(length=1000), nullable=True),
    )
    op.add_column(
        "leads",
        sa.Column("is_archived", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_index(op.f("ix_leads_is_archived"), "leads", ["is_archived"], unique=False)
    op.execute(
        "CREATE INDEX IF NOT EXISTS "
        "ix_leads_telegram_message_id ON leads (telegram_message_id)"
    )
    op.drop_column("leads", "matched_keywords")
    op.drop_index(op.f("ix_leads_category"), table_name="leads")
    op.drop_column("leads", "category")

    op.add_column(
        "telegram_messages",
        sa.Column("sender_first_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "telegram_messages",
        sa.Column("sender_last_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "telegram_messages",
        sa.Column("is_deleted", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_index(
        op.f("ix_telegram_messages_is_deleted"),
        "telegram_messages",
        ["is_deleted"],
        unique=False,
    )
