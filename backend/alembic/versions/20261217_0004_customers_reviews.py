"""Phase 4: customers, enquiries, and reviews."""

from alembic import op

from app.core.database import Base

revision = "20261217_0004"
down_revision = "20261217_0003"

TABLES = (
    "customers", "budget_bands", "inquiries", "inquiry_notes", "inquiry_media",
    "reviews", "review_replies",
)


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, tables=[Base.metadata.tables[name] for name in TABLES])


def downgrade() -> None:
    bind = op.get_bind()
    for name in reversed(TABLES):
        Base.metadata.tables[name].drop(bind=bind, checkfirst=True)
