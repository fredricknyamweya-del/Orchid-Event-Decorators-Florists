from datetime import UTC, date, datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, SmallInteger, Text, UniqueConstraint, event, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UTCDateTime, big_int


class OrderRequest(Base, TimestampMixin):
    __tablename__ = "order_requests"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    public_ref: Mapped[str] = mapped_column(Text, nullable=False)
    customer_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("customers.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    delivery_area_id: Mapped[int] = mapped_column(big_int, ForeignKey("delivery_areas.id", ondelete="RESTRICT", onupdate="NO ACTION"), nullable=False, index=True)
    delivery_fee_kes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    subtotal_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    same_day: Mapped[bool] = mapped_column(Boolean, nullable=False)
    delivery_date: Mapped[date | None] = mapped_column(__import__('sqlalchemy').Date, nullable=True)
    card_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    delivery_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="new")
    __table_args__ = (
        UniqueConstraint("public_ref", name="uq_order_requests_public_ref"),
        CheckConstraint("delivery_fee_kes IS NULL OR delivery_fee_kes >= 0", name="delivery_fee"),
        CheckConstraint("subtotal_kes >= 0", name="subtotal"),
        CheckConstraint("card_message IS NULL OR length(card_message) <= 300", name="card_message"),
        CheckConstraint("delivery_address IS NULL OR length(delivery_address) <= 300", name="address"),
        CheckConstraint("status IN ('new','confirmed','delivered','cancelled')", name="status"),
        Index("ix_order_requests_status_created", "status", "created_at"),
    )


@event.listens_for(OrderRequest, "before_insert")
def set_order_public_ref(_mapper, connection, target):
    if target.public_ref:
        return
    if connection.dialect.name == "postgresql":
        target.public_ref = connection.scalar(__import__("sqlalchemy").text("SELECT next_order_ref()"))
    else:
        row = connection.execute(__import__("sqlalchemy").text("UPDATE order_ref_counter SET last_number = last_number + 1 WHERE id = 1 RETURNING last_number")).scalar_one()
        year = datetime.now(UTC).year
        target.public_ref = f"OR-{year}-{row:06d}"


class OrderRequestItem(Base, TimestampMixin):
    __tablename__ = "order_request_items"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    order_request_id: Mapped[int] = mapped_column(big_int, ForeignKey("order_requests.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, index=True)
    product_id: Mapped[int] = mapped_column(big_int, ForeignKey("products.id", ondelete="RESTRICT", onupdate="NO ACTION"), nullable=False, index=True)
    variant_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("product_variants.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    product_name: Mapped[str] = mapped_column(Text, nullable=False)
    unit_price_kes: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    __table_args__ = (
        CheckConstraint("unit_price_kes >= 0", name="price"),
        CheckConstraint("quantity BETWEEN 1 AND 99", name="quantity"),
        Index("ix_order_request_items_product", "product_id"),
    )


class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    product_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("products.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(Text, nullable=False)
    page_path: Mapped[str] = mapped_column(Text, nullable=False)
    session_hash: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[object] = mapped_column(UTCDateTime(), nullable=False, server_default=func.now())
    __table_args__ = (
        CheckConstraint("event_type IN ('whatsapp_order_click','whatsapp_inquiry_click','call_click','directions_click')", name="type"),
        CheckConstraint("length(page_path) <= 200", name="path"),
        Index("ix_analytics_events_type_created", "event_type", "created_at"),
        Index("ix_analytics_events_product_created", "product_id", "created_at"),
    )
