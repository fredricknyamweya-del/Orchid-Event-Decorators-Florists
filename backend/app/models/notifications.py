from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, Index, SmallInteger, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UTCDateTime, big_int


class NotificationOutbox(Base, TimestampMixin):
    __tablename__ = "notification_outbox"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    channel: Mapped[str] = mapped_column(Text, nullable=False)
    recipient: Mapped[str] = mapped_column(Text, nullable=False)
    subject: Mapped[str | None] = mapped_column(Text, nullable=True)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="pending")
    provider_message_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    read_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    attempts: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    next_attempt_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False, server_default=func.now())
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    inquiry_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("inquiries.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    order_request_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("order_requests.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    sent_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("channel IN ('email','whatsapp')", name="channel"),
        CheckConstraint("status IN ('pending','sending','sent','delivered','read','failed','cancelled')", name="status"),
        CheckConstraint("attempts >= 0", name="attempts"),
        CheckConstraint("(CASE WHEN inquiry_id IS NULL THEN 0 ELSE 1 END) + (CASE WHEN order_request_id IS NULL THEN 0 ELSE 1 END) <= 1", name="owner"),
        Index("ix_notification_outbox_due", "next_attempt_at", sqlite_where=text("status IN ('pending','failed')"), postgresql_where=text("status IN ('pending','failed')")),
    )
