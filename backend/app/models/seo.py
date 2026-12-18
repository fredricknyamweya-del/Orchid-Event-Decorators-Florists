from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, SmallInteger, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, big_int


class SeoMeta(Base, TimestampMixin):
    __tablename__ = "seo_meta"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    product_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("products.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=True, index=True)
    service_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("services.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=True, index=True)
    site_section_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("site_sections.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=True, index=True)
    meta_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    meta_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    og_media_asset_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    canonical_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    noindex: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    __table_args__ = (
        CheckConstraint("(CASE WHEN product_id IS NULL THEN 0 ELSE 1 END) + (CASE WHEN service_id IS NULL THEN 0 ELSE 1 END) + (CASE WHEN site_section_id IS NULL THEN 0 ELSE 1 END) = 1", name="ck_seo_meta_owner"),
        CheckConstraint("meta_title IS NULL OR length(meta_title) <= 70", name="ck_seo_meta_title"),
        CheckConstraint("meta_description IS NULL OR length(meta_description) <= 170", name="ck_seo_meta_description"),
        CheckConstraint("canonical_path IS NULL OR canonical_path LIKE '/%'", name="ck_seo_meta_canonical"),
        Index("uq_seo_meta_product", "product_id", unique=True, sqlite_where=text("product_id IS NOT NULL"), postgresql_where=text("product_id IS NOT NULL")),
        Index("uq_seo_meta_service", "service_id", unique=True, sqlite_where=text("service_id IS NOT NULL"), postgresql_where=text("service_id IS NOT NULL")),
        Index("uq_seo_meta_section", "site_section_id", unique=True, sqlite_where=text("site_section_id IS NOT NULL"), postgresql_where=text("site_section_id IS NOT NULL")),
    )


class Redirect(Base, TimestampMixin):
    __tablename__ = "redirects"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    from_path: Mapped[str] = mapped_column(Text, nullable=False)
    to_path: Mapped[str] = mapped_column(Text, nullable=False)
    status_code: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=301)
    __table_args__ = (
        UniqueConstraint("from_path", name="uq_redirects_from"),
        CheckConstraint("from_path LIKE '/%'", name="ck_redirects_from"),
        CheckConstraint("to_path LIKE '/%' AND to_path <> from_path", name="ck_redirects_to"),
        CheckConstraint("status_code IN (301,302,308)", name="ck_redirects_status"),
    )
