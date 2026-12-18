from datetime import UTC, datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, Text, UniqueConstraint, event, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import CITEXT, TimestampMixin, UTCDateTime, big_int


class Occasion(Base, TimestampMixin):
    __tablename__ = "occasions"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    __table_args__ = (
        UniqueConstraint("slug", name="uq_occasions_slug"),
        CheckConstraint("length(slug) BETWEEN 2 AND 80", name="slug_length"),
        CheckConstraint("slug <> 'images'", name="slug_reserved"),
        CheckConstraint("slug NOT LIKE '% %'", name="slug_format"),
        CheckConstraint("length(name) BETWEEN 2 AND 60", name="name"),
    )


class Flower(Base, TimestampMixin):
    __tablename__ = "flowers"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(CITEXT(), nullable=False)
    __table_args__ = (
        UniqueConstraint("name", name="uq_flowers_name"),
        CheckConstraint("length(name) BETWEEN 2 AND 60", name="name"),
    )


class Product(Base, TimestampMixin):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(Text, nullable=False)
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    base_price_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="draft")
    is_sold_out: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    published_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("length(slug) BETWEEN 2 AND 80", name="slug_length"),
        CheckConstraint("slug <> 'images'", name="slug_reserved"),
        CheckConstraint("slug NOT LIKE '% %'", name="slug_format"),
        CheckConstraint("kind IN ('bouquet','package')", name="kind"),
        CheckConstraint("length(name) BETWEEN 2 AND 120", name="name"),
        CheckConstraint("length(description) BETWEEN 2 AND 2000", name="description"),
        CheckConstraint("base_price_kes BETWEEN 0 AND 10000000", name="price"),
        CheckConstraint("status IN ('draft','published','archived')", name="status"),
        CheckConstraint("status <> 'published' OR published_at IS NOT NULL", name="published"),
        Index("uq_products_slug", "slug", unique=True, sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")),
        Index("ix_products_public", "status", "kind", "sort_order", "id", sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")),
        Index("ix_products_featured", "id", sqlite_where=text("is_featured"), postgresql_where=text("is_featured")),
    )


@event.listens_for(Product, "before_insert")
@event.listens_for(Product, "before_update")
def set_product_published_at(_mapper, _connection, target):
    if target.status == "published" and target.published_at is None:
        target.published_at = datetime.now(UTC)


class ProductVariant(Base, TimestampMixin):
    __tablename__ = "product_variants"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(big_int, ForeignKey("products.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, index=True)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    price_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("length(label) BETWEEN 1 AND 40", name="label"),
        CheckConstraint("price_kes BETWEEN 0 AND 10000000", name="price"),
        Index("uq_product_variants_label", "product_id", "label", unique=True, sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")),
        Index("uq_product_variants_default", "product_id", unique=True, sqlite_where=text("is_default AND deleted_at IS NULL"), postgresql_where=text("is_default AND deleted_at IS NULL")),
    )


class ProductImage(Base):
    __tablename__ = "product_images"
    product_id: Mapped[int] = mapped_column(big_int, ForeignKey("products.id", ondelete="CASCADE", onupdate="NO ACTION"), primary_key=True)
    media_asset_id: Mapped[int] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="RESTRICT", onupdate="NO ACTION"), primary_key=True, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    __table_args__ = (
        CheckConstraint("sort_order >= 0", name="sort"),
        UniqueConstraint("product_id", "sort_order", name="product_images_order", deferrable=True, initially="deferred"),
    )


class ProductOccasion(Base):
    __tablename__ = "product_occasions"
    product_id: Mapped[int] = mapped_column(big_int, ForeignKey("products.id", ondelete="CASCADE", onupdate="NO ACTION"), primary_key=True)
    occasion_id: Mapped[int] = mapped_column(big_int, ForeignKey("occasions.id", ondelete="RESTRICT", onupdate="NO ACTION"), primary_key=True, index=True)
    __table_args__ = (Index("ix_product_occasions_filter", "occasion_id", "product_id"),)


class ProductFlower(Base):
    __tablename__ = "product_flowers"
    product_id: Mapped[int] = mapped_column(big_int, ForeignKey("products.id", ondelete="CASCADE", onupdate="NO ACTION"), primary_key=True)
    flower_id: Mapped[int] = mapped_column(big_int, ForeignKey("flowers.id", ondelete="RESTRICT", onupdate="NO ACTION"), primary_key=True, index=True)
    stem_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    __table_args__ = (CheckConstraint("stem_count IS NULL OR stem_count > 0", name="stems"), Index("ix_product_flowers_filter", "flower_id", "product_id"))


class PackageItem(Base, TimestampMixin):
    __tablename__ = "package_items"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(big_int, ForeignKey("products.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, index=True)
    item_name: Mapped[str] = mapped_column(Text, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    __table_args__ = (
        CheckConstraint("length(item_name) BETWEEN 1 AND 120", name="name"),
        CheckConstraint("quantity >= 1", name="quantity"),
        Index("ix_package_items_product_sort", "product_id", "sort_order"),
    )


class ProductPriceHistory(Base):
    __tablename__ = "product_price_history"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(big_int, ForeignKey("products.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, index=True)
    variant_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("product_variants.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    old_price_kes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_price_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    changed_by_admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False, server_default=func.now())
    __table_args__ = (CheckConstraint("new_price_kes >= 0", name="new"), Index("ix_product_price_history_product_created", "product_id", "created_at"))
