from pathlib import Path

from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import DATABASE_URL


NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)

    def to_dict(self, excludes=None):
        from app.utils.serialization import serialize_model

        return serialize_model(self, excludes=excludes)

    def serialize(self, excludes=None):
        return self.to_dict(excludes=excludes)


if DATABASE_URL.startswith("sqlite"):
    if DATABASE_URL.startswith("sqlite:///instance/"):
        Path("instance").mkdir(parents=True, exist_ok=True)
    connect_args = {"check_same_thread": False}
    if ":memory:" in DATABASE_URL or "mode=memory" in DATABASE_URL:
        engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False, "uri": True}, poolclass=StaticPool)
    else:
        engine = create_engine(DATABASE_URL, connect_args=connect_args)

    @event.listens_for(engine, "connect")
    def configure_sqlite(dbapi_connection, _record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()
        dbapi_connection.create_function("char_length", 1, lambda value: len(value) if value is not None else None)
else:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )

    @event.listens_for(engine, "connect")
    def set_postgres_timezone(dbapi_connection, _record):
        dbapi_connection.execute("SET TIME ZONE 'UTC'")


SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()