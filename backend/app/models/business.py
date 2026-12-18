from datetime import date, datetime, time

from sqlalchemy import Boolean, CheckConstraint, Date, ForeignKey, Integer, Numeric, SmallInteger, Text, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import CITEXT, TimestampMixin, UTCDateTime, big_int


class BusinessProfile(Base, TimestampMixin):
    __tablename__ = "business_profile"
    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    business_name: Mapped[str] = mapped_column(Text, nullable=False)
    tagline: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    email: Mapped[str | None] = mapped_column(CITEXT(), nullable=True)
    address_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    postal_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    latitude: Mapped[float | None] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[float | None] = mapped_column(Numeric(9, 6), nullable=True)
    maps_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    same_day_cutoff: Mapped[time] = mapped_column(Time, nullable=False, default=time(12, 0))
    timezone: Mapped[str] = mapped_column(Text, nullable=False, default="Africa/Nairobi")
    announcement_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    announcement_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    __table_args__ = (CheckConstraint("id = 1", name="ck_business_profile_singleton"), CheckConstraint("length(business_name) BETWEEN 2 AND 120", name="ck_business_profile_name"), CheckConstraint("tagline IS NULL OR length(tagline) <= 200", name="ck_business_profile_tagline"), CheckConstraint("latitude IS NULL OR latitude BETWEEN -90 AND 90", name="ck_business_profile_latitude"), CheckConstraint("longitude IS NULL OR longitude BETWEEN -180 AND 180", name="ck_business_profile_longitude"), CheckConstraint("maps_url IS NULL OR substr(maps_url, 1, 8) = 'https://'", name="ck_business_profile_maps"), CheckConstraint("announcement_text IS NULL OR length(announcement_text) <= 200", name="ck_business_profile_announcement"))


class BusinessPhone(Base, TimestampMixin):
    __tablename__ = "business_phones"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    business_profile_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey("business_profile.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, default=1)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    phone: Mapped[str] = mapped_column(Text, nullable=False)
    is_whatsapp: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    __table_args__ = (UniqueConstraint("phone", name="uq_business_phones_phone"), CheckConstraint("length(label) <= 40", name="ck_business_phones_label"), CheckConstraint("length(phone) = 12 AND substr(phone, 1, 3) = '254'", name="ck_business_phones_phone"))


class OpeningHour(Base, TimestampMixin):
    __tablename__ = "opening_hours"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    business_profile_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey("business_profile.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, default=1)
    weekday: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    opens_at: Mapped[time | None] = mapped_column(Time, nullable=True)
    closes_at: Mapped[time | None] = mapped_column(Time, nullable=True)
    is_closed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    __table_args__ = (CheckConstraint("weekday BETWEEN 0 AND 6", name="ck_opening_hours_weekday"), CheckConstraint("is_closed OR (opens_at IS NOT NULL AND closes_at IS NOT NULL AND opens_at < closes_at)", name="ck_opening_hours_times"), UniqueConstraint("business_profile_id", "weekday", name="uq_opening_hours_profile_day"))


class BusinessClosure(Base, TimestampMixin):
    __tablename__ = "business_closures"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    business_profile_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey("business_profile.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, default=1)
    closed_on: Mapped[date] = mapped_column(Date, nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    __table_args__ = (UniqueConstraint("business_profile_id", "closed_on", name="uq_business_closures_profile_date"), CheckConstraint("reason IS NULL OR length(reason) <= 120", name="ck_business_closures_reason"))


class SocialLink(Base, TimestampMixin):
    __tablename__ = "social_links"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    business_profile_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey("business_profile.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, default=1)
    platform: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    __table_args__ = (CheckConstraint("platform IN ('facebook','instagram','tiktok','x','youtube','linkedin')", name="ck_social_links_platform"), CheckConstraint("substr(url, 1, 8) = 'https://'", name="ck_social_links_url"), UniqueConstraint("business_profile_id", "platform", name="uq_social_links_profile_platform"))


class DeliveryArea(Base, TimestampMixin):
    __tablename__ = "delivery_areas"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(CITEXT(), nullable=False)
    fee_kes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    __table_args__ = (UniqueConstraint("name", name="uq_delivery_areas_name"), CheckConstraint("length(name) BETWEEN 2 AND 80", name="ck_delivery_areas_name"), CheckConstraint("fee_kes IS NULL OR fee_kes >= 0", name="ck_delivery_areas_fee"))
