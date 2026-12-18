from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import AuditPayload, CITEXT, CreatedOnlyMixin, TimestampMixin, UTCDateTime, big_int


class Admin(Base, TimestampMixin):
    __tablename__ = "admins"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(CITEXT(), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(Text, nullable=False, default="editor")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    last_login_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        UniqueConstraint("email", name="uq_admins_email"),
        CheckConstraint("char_length(full_name) BETWEEN 2 AND 100", name="ck_admins_full_name"),
        CheckConstraint("role IN ('owner', 'editor')", name="ck_admins_role"),
    )


class RevokedToken(Base, CreatedOnlyMixin):
    __tablename__ = "revoked_tokens"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    jti: Mapped[str] = mapped_column(Text, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    __table_args__ = (UniqueConstraint("jti", name="uq_revoked_tokens_jti"), Index("ix_revoked_tokens_expires_at", "expires_at"))


class LoginAttempt(Base, CreatedOnlyMixin):
    __tablename__ = "login_attempts"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(CITEXT(), nullable=False)
    ip_hash: Mapped[str] = mapped_column(Text, nullable=False)
    succeeded: Mapped[bool] = mapped_column(Boolean, nullable=False)
    __table_args__ = (Index("ix_login_attempts_email_created", "email", "created_at"), Index("ix_login_attempts_ip_created", "ip_hash", "created_at"))


class AuditLog(Base, CreatedOnlyMixin):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(big_int, primary_key=True, autoincrement=True)
    actor_admin_id: Mapped[int | None] = mapped_column(big_int, ForeignKey("admins.id", ondelete="SET NULL", onupdate="NO ACTION"), nullable=True, index=True)
    actor_email: Mapped[str] = mapped_column(CITEXT(), nullable=False)
    action: Mapped[str] = mapped_column(Text, nullable=False)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_id: Mapped[int | None] = mapped_column(big_int, nullable=True)
    changes: Mapped[dict] = mapped_column(AuditPayload(), nullable=False, server_default="{}")
    ip_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    __table_args__ = (
        CheckConstraint("action IN ('create','update','delete','login','logout','publish','moderate')", name="ck_audit_log_action"),
        Index("ix_audit_log_entity", "entity_type", "entity_id", "created_at"),
        Index("ix_audit_log_actor_created", "actor_admin_id", "created_at"),
    )
