"""Persist expiring media upload intents."""

from collections.abc import Sequence

from alembic import op

from app.core.database import Base
from app.models.media import MediaUpload

revision = "20261225_0008"
down_revision = "20261218_0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    Base.metadata.create_all(bind=op.get_bind(), tables=[MediaUpload.__table__])


def downgrade() -> None:
    MediaUpload.__table__.drop(bind=op.get_bind(), checkfirst=True)