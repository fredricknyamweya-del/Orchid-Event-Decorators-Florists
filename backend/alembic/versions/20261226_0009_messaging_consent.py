"""Add messaging delivery metadata and customer unsubscribe fields."""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision = "20261226_0009"
down_revision = "20261225_0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def table_columns(table_name: str) -> set[str]:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    return {column["name"] for column in inspector.get_columns(table_name)}


def upgrade() -> None:
    customer_columns = table_columns("customers")
    if "unsubscribed_at" not in customer_columns:
        op.add_column("customers", sa.Column("unsubscribed_at", sa.DateTime(timezone=True), nullable=True))
    if "consent_source" not in customer_columns:
        op.add_column("customers", sa.Column("consent_source", sa.Text(), nullable=True))

    notification_columns = table_columns("notification_outbox")
    if "provider_message_id" not in notification_columns:
        op.add_column("notification_outbox", sa.Column("provider_message_id", sa.Text(), nullable=True))
    if "delivered_at" not in notification_columns:
        op.add_column("notification_outbox", sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True))
    if "read_at" not in notification_columns:
        op.add_column("notification_outbox", sa.Column("read_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    notification_columns = table_columns("notification_outbox")
    customer_columns = table_columns("customers")
    for table_name, column_name in (
        ("notification_outbox", "read_at"),
        ("notification_outbox", "delivered_at"),
        ("notification_outbox", "provider_message_id"),
        ("customers", "consent_source"),
        ("customers", "unsubscribed_at"),
    ):
        columns = notification_columns if table_name == "notification_outbox" else customer_columns
        if column_name in columns:
            op.drop_column(table_name, column_name)
