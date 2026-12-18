from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import CITEXT, TimestampMixin, UTCDateTime, big_int


class SiteSection(Base, TimestampMixin):
    __tablename__ = "site_sections"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    section_key: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    subtitle: Mapped[str | None] = mapped_column(Text, nullable=True)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    cta_label: Mapped[str | None] = mapped_column(Text, nullable=True)
    cta_target: Mapped[str | None] = mapped_column(Text, nullable=True)
    media_asset_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    updated_by_admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    __table_args__ = (UniqueConstraint("section_key", name="uq_site_sections_key"), CheckConstraint("length(title) <= 160", name="ck_site_sections_title"), CheckConstraint("length(subtitle) <= 300", name="ck_site_sections_subtitle"), CheckConstraint("length(body) <= 5000", name="ck_site_sections_body"), CheckConstraint("length(cta_label) <= 40", name="ck_site_sections_cta_label"), CheckConstraint("cta_target IS NULL OR substr(cta_target, 1, 1) IN ('#','/') OR substr(cta_target, 1, 8) = 'https://'", name="ck_site_sections_cta_target"))


class Service(Base, TimestampMixin):
    __tablename__ = "services"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    media_asset_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (CheckConstraint("length(slug) BETWEEN 2 AND 80", name="ck_services_slug_length"), CheckConstraint("slug <> 'images'", name="ck_services_slug_reserved"), CheckConstraint("length(title) BETWEEN 2 AND 120", name="ck_services_title"), CheckConstraint("length(summary) BETWEEN 2 AND 300", name="ck_services_summary"), CheckConstraint("body IS NULL OR length(body) <= 5000", name="ck_services_body"), Index("uq_services_slug", "slug", unique=True, sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")), Index("ix_services_active_sort", "is_active", "sort_order", sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")))


class Client(Base, TimestampMixin):
    __tablename__ = "clients"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(CITEXT(), nullable=False)
    logo_media_asset_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    is_visible: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (CheckConstraint("length(name) BETWEEN 2 AND 120", name="ck_clients_name"), Index("uq_clients_name", "name", unique=True, sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")))


class PortfolioItem(Base, TimestampMixin):
    __tablename__ = "portfolio_items"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    caption: Mapped[str | None] = mapped_column(Text, nullable=True)
    service_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("services.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    occasion_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("occasions.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    is_visible: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (CheckConstraint("length(title) BETWEEN 2 AND 120", name="ck_portfolio_items_title"), CheckConstraint("caption IS NULL OR length(caption) <= 500", name="ck_portfolio_items_caption"), Index("ix_portfolio_items_visible_sort", "is_visible", "sort_order", sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")))


class PortfolioItemMedia(Base):
    __tablename__ = "portfolio_item_media"
    portfolio_item_id: Mapped[int] = mapped_column(big_int, ForeignKey("portfolio_items.id", ondelete="CASCADE", onupdate="NO ACTION"), primary_key=True)
    media_asset_id: Mapped[int] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="RESTRICT", onupdate="NO ACTION"), primary_key=True, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class FAQ(Base, TimestampMixin):
    __tablename__ = "faqs"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    service_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("services.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=True, index=True)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (CheckConstraint("length(question) BETWEEN 5 AND 200", name="ck_faqs_question"), CheckConstraint("length(answer) BETWEEN 5 AND 2000", name="ck_faqs_answer"), Index("ix_faqs_public_sort", "service_id", "sort_order", sqlite_where=text("is_published AND deleted_at IS NULL"), postgresql_where=text("is_published AND deleted_at IS NULL")))
