from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, Index, SmallInteger, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UTCDateTime, big_int


class Review(Base, TimestampMixin):
    __tablename__ = "reviews"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    customer_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("customers.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    product_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("products.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    occasion_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("occasions.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    moderated_by_admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    rating: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="pending")
    source: Mapped[str] = mapped_column(Text, nullable=False, default="website")
    moderated_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("length(display_name) BETWEEN 2 AND 60", name="ck_reviews_display_name"),
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_reviews_rating"),
        CheckConstraint("length(comment) BETWEEN 10 AND 1000", name="ck_reviews_comment"),
        CheckConstraint("status IN ('pending','approved','rejected')", name="ck_reviews_status"),
        CheckConstraint("source IN ('website','facebook','manual')", name="ck_reviews_source"),
        CheckConstraint("status = 'pending' OR moderated_at IS NOT NULL", name="ck_reviews_moderated"),
        Index("ix_reviews_status_created", "status", "created_at", sqlite_where=text("deleted_at IS NULL"), postgresql_where=text("deleted_at IS NULL")),
        Index("ix_reviews_public_product_rating", "product_id", "rating", sqlite_where=text("status = 'approved' AND deleted_at IS NULL"), postgresql_where=text("status = 'approved' AND deleted_at IS NULL")),
    )


class ReviewReply(Base, TimestampMixin):
    __tablename__ = "review_replies"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    review_id: Mapped[int] = mapped_column(big_int, ForeignKey("reviews.id", ondelete="CASCADE", onupdate="NO ACTION"), nullable=False, unique=True, index=True)
    admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    reply: Mapped[str] = mapped_column(Text, nullable=False)
    __table_args__ = (CheckConstraint("length(reply) BETWEEN 2 AND 1000", name="ck_review_replies_reply"),)
