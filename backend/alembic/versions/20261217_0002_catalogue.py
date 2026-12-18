"""Phase 2: catalogue."""

from collections.abc import Sequence

from alembic import op

from app.core.database import Base

revision = "20261217_0002"
down_revision = "20261216_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = (
    "occasions", "flowers", "products", "product_variants", "product_images",
    "product_occasions", "product_flowers", "package_items", "product_price_history",
)


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, tables=[Base.metadata.tables[name] for name in TABLES])


def downgrade() -> None:
    bind = op.get_bind()
    for name in reversed(TABLES):
        Base.metadata.tables[name].drop(bind=bind, checkfirst=True)
