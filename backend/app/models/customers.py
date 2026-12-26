from datetime import date, datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import CITEXT, TimestampMixin, UTCDateTime, big_int


class Customer(Base, TimestampMixin):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)
    phone: Mapped[str | None] = mapped_column(Text, nullable=True)
    email: Mapped[str | None] = mapped_column(CITEXT(), nullable=True)
    marketing_opt_in: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    consent_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    unsubscribed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    consent_source: Mapped[str | None] = mapped_column(Text, nullable=True)
    anonymized_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        UniqueConstraint("phone", name="uq_customers_phone"),
        CheckConstraint("length(full_name) BETWEEN 2 AND 100", name="name"),
        CheckConstraint("anonymized_at IS NOT NULL OR (phone IS NOT NULL AND length(phone) = 12 AND substr(phone, 1, 3) = '254')", name="phone"),
        CheckConstraint("NOT marketing_opt_in OR consent_at IS NOT NULL", name="consent"),
        CheckConstraint("consent_source IS NULL OR length(consent_source) <= 100", name="consent_source"),
    )


class BudgetBand(Base, TimestampMixin):
    __tablename__ = "budget_bands"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    min_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    max_kes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    __table_args__ = (UniqueConstraint("label", name="uq_budget_bands_label"), CheckConstraint("min_kes >= 0", name="min"), CheckConstraint("max_kes IS NULL OR max_kes > min_kes", name="max"))


class Inquiry(Base, TimestampMixin):
    __tablename__ = "inquiries"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(big_int, ForeignKey("customers.id", ondelete="RESTRICT", onupdate="NO ACTION"), nullable=False, index=True)
    occasion_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("occasions.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    service_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("services.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    budget_band_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("budget_bands.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    assigned_admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    event_date: Mapped[date | None] = mapped_column(__import__('sqlalchemy').Date, nullable=True)
    venue: Mapped[str | None] = mapped_column(Text, nullable=True)
    preferences: Mapped[str | None] = mapped_column(Text, nullable=True)
    details: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="new")
    closed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("venue IS NULL OR length(venue) <= 200", name="venue"),
        CheckConstraint("preferences IS NULL OR length(preferences) <= 1000", name="preferences"),
        CheckConstraint("length(details) BETWEEN 5 AND 2000", name="details"),
        CheckConstraint("status IN ('new','contacted','closed')", name="status"),
        CheckConstraint("((status = 'closed') AND (closed_at IS NOT NULL)) OR ((status <> 'closed') AND (closed_at IS NULL))", name="closed"),
        Index("ix_inquiries_status_created", "status", "created_at"),
        Index("ix_inquiries_customer_created", "customer_id", "created_at"),
        Index("ix_inquiries_assigned_open", "assigned_admin_id", sqlite_where=text("status <> 'closed'"), postgresql_where=text("status <> 'closed'")),
    )


class InquiryNote(Base, TimestampMixin):
    __tablename__ = "inquiry_notes"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    inquiry_id: Mapped[int] = mapped_column(big_int, ForeignKey("inquiries.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, index=True)
    admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    note: Mapped[str] = mapped_column(Text, nullable=False)
    __table_args__ = (CheckConstraint("length(note) BETWEEN 1 AND 2000", name="note"), Index("ix_inquiry_notes_inquiry_created", "inquiry_id", "created_at"))


class InquiryMedia(Base):
    __tablename__ = "inquiry_media"
    inquiry_id: Mapped[int] = mapped_column(big_int, ForeignKey("inquiries.id", ondelete="CASCADE", onupdate="NO ACTION"), primary_key=True)
    media_asset_id: Mapped[int] = mapped_column(big_int, ForeignKey("media_assets.id", ondelete="RESTRICT", onupdate="NO ACTION"), primary_key=True, index=True)
