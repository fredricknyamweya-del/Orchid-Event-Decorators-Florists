"""Phase 1: identity and media.

Revision ID: 20261216_0001
Revises:
"""

from collections.abc import Sequence

from alembic import op
from sqlalchemy import inspect

from app.core.database import Base

revision: str = "20261216_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PHASE_TABLES = (
    "admins", "revoked_tokens", "login_attempts", "audit_log",
    "media_assets", "media_variants",
)


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS citext")

    inspector = inspect(bind)
    if "products" in inspector.get_table_names() and "legacy_products" not in inspector.get_table_names():
        op.rename_table("products", "legacy_products")

    tables = [Base.metadata.tables[name] for name in PHASE_TABLES]
    Base.metadata.create_all(bind=bind, tables=tables)


def downgrade() -> None:
    bind = op.get_bind()
    for name in reversed(PHASE_TABLES):
        Base.metadata.tables[name].drop(bind=bind, checkfirst=True)

    inspector = inspect(bind)
    if "legacy_products" in inspector.get_table_names() and "products" not in inspector.get_table_names():
        op.rename_table("legacy_products", "products")