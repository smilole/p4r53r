"""Initial database layer.

Revision ID: 20260707_1309
Revises:
Create Date: 2026-07-07 13:09:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "20260707_1309"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


lead_status = sa.Enum(
    "NEW",
    "IN_PROGRESS",
    "ANSWERED",
    "CLOSED",
    name="lead_status",
)
lead_priority = sa.Enum(
    "LOW",
    "MEDIUM",
    "HIGH",
    name="lead_priority",
)


def upgrade() -> None:
    op.create_table(
        "telegram_accounts",
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.Column("session_name", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_telegram_accounts")),
    )
    op.create_index(op.f("ix_telegram_accounts_phone"), "telegram_accounts", ["phone"], unique=False)
    op.create_index(
        op.f("ix_telegram_accounts_session_name"),
        "telegram_accounts",
        ["session_name"],
        unique=False,
    )

    op.create_table(
        "telegram_chats",
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("username", sa.String(length=255), nullable=True),
        sa.Column("chat_type", sa.String(length=50), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_telegram_chats")),
    )
    op.create_index(op.f("ix_telegram_chats_chat_type"), "telegram_chats", ["chat_type"], unique=False)
    op.create_index(op.f("ix_telegram_chats_telegram_id"), "telegram_chats", ["telegram_id"], unique=False)
    op.create_index(op.f("ix_telegram_chats_username"), "telegram_chats", ["username"], unique=False)

    op.create_table(
        "telegram_messages",
        sa.Column("telegram_chat_id", sa.Integer(), nullable=False),
        sa.Column("telegram_account_id", sa.Integer(), nullable=False),
        sa.Column("telegram_message_id", sa.Integer(), nullable=False),
        sa.Column("sender_id", sa.BigInteger(), nullable=False),
        sa.Column("sender_username", sa.String(length=255), nullable=True),
        sa.Column("sender_first_name", sa.String(length=255), nullable=True),
        sa.Column("sender_last_name", sa.String(length=255), nullable=True),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("message_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_comment", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("is_deleted", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["telegram_account_id"],
            ["telegram_accounts.id"],
            name=op.f("fk_telegram_messages_telegram_account_id_telegram_accounts"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["telegram_chat_id"],
            ["telegram_chats.id"],
            name=op.f("fk_telegram_messages_telegram_chat_id_telegram_chats"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_telegram_messages")),
        sa.UniqueConstraint(
            "telegram_chat_id",
            "telegram_message_id",
            name="uq_telegram_messages_chat_id_message_id",
        ),
    )
    op.create_index(
        op.f("ix_telegram_messages_is_comment"),
        "telegram_messages",
        ["is_comment"],
        unique=False,
    )
    op.create_index(
        op.f("ix_telegram_messages_is_deleted"),
        "telegram_messages",
        ["is_deleted"],
        unique=False,
    )
    op.create_index(
        op.f("ix_telegram_messages_message_date"),
        "telegram_messages",
        ["message_date"],
        unique=False,
    )
    op.create_index(
        op.f("ix_telegram_messages_sender_id"),
        "telegram_messages",
        ["sender_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_telegram_messages_sender_username"),
        "telegram_messages",
        ["sender_username"],
        unique=False,
    )
    op.create_index(
        op.f("ix_telegram_messages_telegram_account_id"),
        "telegram_messages",
        ["telegram_account_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_telegram_messages_telegram_chat_id"),
        "telegram_messages",
        ["telegram_chat_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_telegram_messages_telegram_message_id"),
        "telegram_messages",
        ["telegram_message_id"],
        unique=False,
    )

    op.create_table(
        "leads",
        sa.Column("telegram_message_id", sa.Integer(), nullable=False),
        sa.Column("status", lead_status, server_default="NEW", nullable=False),
        sa.Column("priority", lead_priority, server_default="MEDIUM", nullable=False),
        sa.Column("score", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("manager_note", sa.String(length=1000), nullable=True),
        sa.Column("is_archived", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["telegram_message_id"],
            ["telegram_messages.id"],
            name=op.f("fk_leads_telegram_message_id_telegram_messages"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_leads")),
        sa.UniqueConstraint("telegram_message_id", name=op.f("uq_leads_telegram_message_id")),
    )
    op.create_index(op.f("ix_leads_is_archived"), "leads", ["is_archived"], unique=False)
    op.create_index(op.f("ix_leads_telegram_message_id"), "leads", ["telegram_message_id"], unique=False)

    op.create_table(
        "replies",
        sa.Column("lead_id", sa.Integer(), nullable=False),
        sa.Column("telegram_reply_message_id", sa.Integer(), nullable=True),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["lead_id"],
            ["leads.id"],
            name=op.f("fk_replies_lead_id_leads"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["telegram_reply_message_id"],
            ["telegram_messages.id"],
            name=op.f("fk_replies_telegram_reply_message_id_telegram_messages"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_replies")),
    )
    op.create_index(op.f("ix_replies_lead_id"), "replies", ["lead_id"], unique=False)
    op.create_index(op.f("ix_replies_sent_at"), "replies", ["sent_at"], unique=False)
    op.create_index(
        op.f("ix_replies_telegram_reply_message_id"),
        "replies",
        ["telegram_reply_message_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_replies_telegram_reply_message_id"), table_name="replies")
    op.drop_index(op.f("ix_replies_sent_at"), table_name="replies")
    op.drop_index(op.f("ix_replies_lead_id"), table_name="replies")
    op.drop_table("replies")

    op.drop_index(op.f("ix_leads_telegram_message_id"), table_name="leads")
    op.drop_index(op.f("ix_leads_is_archived"), table_name="leads")
    op.drop_table("leads")

    op.drop_index(op.f("ix_telegram_messages_telegram_message_id"), table_name="telegram_messages")
    op.drop_index(op.f("ix_telegram_messages_telegram_chat_id"), table_name="telegram_messages")
    op.drop_index(op.f("ix_telegram_messages_telegram_account_id"), table_name="telegram_messages")
    op.drop_index(op.f("ix_telegram_messages_sender_username"), table_name="telegram_messages")
    op.drop_index(op.f("ix_telegram_messages_sender_id"), table_name="telegram_messages")
    op.drop_index(op.f("ix_telegram_messages_message_date"), table_name="telegram_messages")
    op.drop_index(op.f("ix_telegram_messages_is_deleted"), table_name="telegram_messages")
    op.drop_index(op.f("ix_telegram_messages_is_comment"), table_name="telegram_messages")
    op.drop_table("telegram_messages")

    op.drop_index(op.f("ix_telegram_chats_username"), table_name="telegram_chats")
    op.drop_index(op.f("ix_telegram_chats_telegram_id"), table_name="telegram_chats")
    op.drop_index(op.f("ix_telegram_chats_chat_type"), table_name="telegram_chats")
    op.drop_table("telegram_chats")

    op.drop_index(op.f("ix_telegram_accounts_session_name"), table_name="telegram_accounts")
    op.drop_index(op.f("ix_telegram_accounts_phone"), table_name="telegram_accounts")
    op.drop_table("telegram_accounts")

    bind = op.get_bind()
    lead_priority.drop(bind, checkfirst=True)
    lead_status.drop(bind, checkfirst=True)
