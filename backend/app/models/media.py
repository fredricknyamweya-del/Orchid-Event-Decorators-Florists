from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, String, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UTCDateTime, big_int


class MediaAsset(Base, TimestampMixin):
    __tablename__ = "media_assets"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    storage_provider: Mapped[str] = mapped_column(Text, nullable=False, default="local")
    storage_key: Mapped[str] = mapped_column(Text, nullable=False)
    checksum_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    mime_type: Mapped[str] = mapped_column(Text, nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    width: Mapped[int] = mapped_column(Integer, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    alt_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    origin: Mapped[str] = mapped_column(Text, nullable=False, default="admin")
    uploaded_by_admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("storage_provider IN ('local','s3','cloudinary')", name="provider"),
        CheckConstraint("mime_type IN ('image/jpeg','image/png','image/webp','image/gif')", name="mime"),
        CheckConstraint("size_bytes BETWEEN 1 AND 5242880", name="size"),
        CheckConstraint("width > 0", name="width"),
        CheckConstraint("height > 0", name="height"),
        CheckConstraint("alt_text IS NULL OR length(alt_text) <= 200", name="alt"),
        CheckConstraint("origin IN ('admin','customer')", name="origin"),
        Index("uq_media_assets_storage", "storage_provider", "storage_key", unique=True, sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")),
        Index("uq_media_assets_checksum", "checksum_sha256", unique=True, sqlite_where=text("deleted_at IS NULL AND origin = 'admin'"), postgresql_where=text("deleted_at IS NULL AND origin = 'admin'")),
        Index("ix_media_assets_origin_created", "origin", "created_at"),
    )


class MediaVariant(Base, TimestampMixin):
    __tablename__ = "media_variants"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    media_asset_id: Mapped[int] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, index=True)
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(Text, nullable=False)
    width: Mapped[int] = mapped_column(Integer, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    __table_args__ = (
        CheckConstraint("kind IN ('thumb','medium','large','webp','avif')", name="kind"),
        CheckConstraint("width > 0", name="width"),
        CheckConstraint("height > 0", name="height"),
        CheckConstraint("size_bytes > 0", name="size"),
        UniqueConstraint("media_asset_id", "kind", name="uq_media_variants_asset_kind"),
    )


class MediaUpload(Base, TimestampMixin):
    __tablename__ = "media_uploads"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    storage_key: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    mime_type: Mapped[str] = mapped_column(Text, nullable=False)
    requested_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="pending")
    media_asset_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True)
    uploaded_by_admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("status IN ('pending','completed','failed','expired')", name="status"),
        CheckConstraint("mime_type IN ('image/jpeg','image/png','image/webp','image/gif')", name="mime"),
        CheckConstraint("requested_size_bytes BETWEEN 1 AND 5242880", name="size"),
        Index("ix_media_uploads_status_expiry", "status", "expires_at"),
    )
