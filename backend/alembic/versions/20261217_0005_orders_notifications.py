"""Phase 5: orders, analytics, and notifications."""

from alembic import op

from app.core.database import Base

revision = "20261217_0005"
down_revision = "20261217_0004"

TABLES = ("order_requests", "order_request_items", "analytics_events", "notification_outbox")


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, tables=[Base.metadata.tables[name] for name in TABLES])


def downgrade() -> None:
    bind = op.get_bind()
    for name in reversed(TABLES):
        Base.metadata.tables[name].drop(bind=bind, checkfirst=True)
