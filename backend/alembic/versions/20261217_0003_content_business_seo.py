"""Phase 3: site content, business profile, and SEO."""

from collections.abc import Sequence

from alembic import op

from app.core.database import Base

revision = "20261217_0003"
down_revision = "20261217_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = (
    "site_sections", "services", "clients", "portfolio_items", "portfolio_item_media", "faqs",
    "business_profile", "business_phones", "opening_hours", "business_closures", "social_links", "delivery_areas",
    "seo_meta", "redirects",
)


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, tables=[Base.metadata.tables[name] for name in TABLES])


def downgrade() -> None:
    bind = op.get_bind()
    for name in reversed(TABLES):
        Base.metadata.tables[name].drop(bind=bind, checkfirst=True)
