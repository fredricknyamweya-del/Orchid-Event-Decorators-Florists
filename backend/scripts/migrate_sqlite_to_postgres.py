import argparse
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sqlalchemy as sa
from sqlalchemy.engine import make_url

from app.models import business, catalogue, content, customers, identity, media, notifications, orders, reviews, seo


DEFAULT_SOURCE = "sqlite:///instance/orchid_dev.db"


def backup_sqlite(source_url: str, backup_dir: Path) -> Path:
    url = make_url(source_url)
    if url.get_backend_name() != "sqlite":
        raise ValueError("The source must be a SQLite database URL.")
    if not url.database or url.database == ":memory:":
        raise ValueError("Cannot back up an in-memory SQLite database.")

    source_path = Path(url.database)
    if not source_path.is_absolute():
        source_path = Path.cwd() / source_path
    if not source_path.is_file():
        raise FileNotFoundError(f"SQLite database not found: {source_path}")

    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"orchid-pre-postgres-{source_path.stem}.sqlite3"
    source = sqlite3.connect(f"file:{source_path}?mode=ro", uri=True)
    target = sqlite3.connect(backup_path)
    try:
        source.backup(target)
        result = target.execute("PRAGMA integrity_check").fetchone()
        if not result or result[0] != "ok":
            raise RuntimeError("SQLite backup failed its integrity check.")
    finally:
        target.close()
        source.close()
    backup_path.chmod(0o600)
    return backup_path


def table_row_count(connection: sa.Connection, table: sa.Table) -> int:
    return connection.execute(sa.select(sa.func.count()).select_from(table)).scalar_one()


def migration_tables(source_engine: sa.Engine, target_engine: sa.Engine):
    source_inspector = sa.inspect(source_engine)
    target_inspector = sa.inspect(target_engine)

    source_names = set(source_inspector.get_table_names())
    target_names = set(target_inspector.get_table_names())

    return [
        name
        for name in target_names & source_names
        if name != "alembic_version"
    ]


def migrate(source_url: str, target_url: str, replace: bool, dry_run: bool, backup_dir: Path) -> dict:
    source_url_object = make_url(source_url)
    target_url_object = make_url(target_url)
    if source_url_object.get_backend_name() != "sqlite":
        raise ValueError("The source must be a SQLite database URL.")
    if target_url_object.get_backend_name() != "postgresql":
        raise ValueError("The target must be a PostgreSQL database URL.")

    backup_path = backup_sqlite(source_url, backup_dir)
    if dry_run:
        return {"backup": str(backup_path), "dry_run": True, "copied_rows": 0}

    source_engine = sa.create_engine(source_url)
    target_engine = sa.create_engine(target_url, pool_pre_ping=True)

    try:
        names = migration_tables(source_engine, target_engine)

        with target_engine.begin() as target_connection:
            target_inspector = sa.inspect(target_engine)
            if not replace:
                nonempty = []
                for name in names:
                    target_table = sa.Table(name, sa.MetaData(), autoload_with=target_engine)
                    if table_row_count(target_connection, target_table) > 0:
                        nonempty.append(name)
                if nonempty:
                    raise RuntimeError(
                        "Target PostgreSQL database is not empty: " + ", ".join(sorted(nonempty))
                    )

            if replace:
                for name in sorted(names):
                    target_connection.execute(sa.text(f'TRUNCATE TABLE "{name}" CASCADE'))

        copied_rows = 0
        with source_engine.connect() as source_connection:
            with target_engine.begin() as target_connection:
                for name in sorted(names):
                    source_table = sa.Table(name, sa.MetaData(), autoload_with=source_engine)
                    target_table = sa.Table(name, sa.MetaData(), autoload_with=target_engine)
                    rows = [dict(row) for row in source_connection.execute(sa.select(source_table)).mappings()]
                    if rows:
                        target_connection.execute(target_table.insert(), rows)
                        copied_rows += len(rows)

                for name in sorted(names):
                    table = sa.Table(name, sa.MetaData(), autoload_with=target_engine)
                    primary_key = table.primary_key.columns
                    if len(primary_key) != 1:
                        continue
                    column = next(iter(primary_key)).name
                    result = target_connection.execute(
                        sa.text("SELECT pg_get_serial_sequence(:table_name, :column_name)"),
                        {"table_name": f"public.{name}", "column_name": column},
                    ).scalar()
                    if result:
                        target_connection.execute(
                            sa.text(
                                f'SELECT setval(pg_get_serial_sequence(:table_name, :column_name), '
                                f'COALESCE((SELECT MAX("{column}") FROM "{name}"), 1), true)'
                            ),
                            {"table_name": f"public.{name}", "column_name": column},
                        )

        return {"backup": str(backup_path), "dry_run": False, "copied_rows": copied_rows}
    finally:
        source_engine.dispose()
        target_engine.dispose()


def main() -> int:
    parser = argparse.ArgumentParser(description="Copy a complete SQLite database into a migrated PostgreSQL database.")
    parser.add_argument("--source", default=DEFAULT_SOURCE, help="SQLAlchemy SQLite URL")
    parser.add_argument("--target", default=None, help="SQLAlchemy PostgreSQL URL")
    parser.add_argument("--replace", action="store_true", help="Truncate matching target tables before copying")
    parser.add_argument("--dry-run", action="store_true", help="Back up SQLite and validate URLs without copying")
    parser.add_argument("--backup-dir", type=Path, default=Path("backups"))
    arguments = parser.parse_args()

    target_url = arguments.target or __import__("os").getenv("POSTGRES_DATABASE_URL")
    if not target_url:
        parser.error("provide --target or set POSTGRES_DATABASE_URL")

    try:
        result = migrate(arguments.source, target_url, arguments.replace, arguments.dry_run, arguments.backup_dir)
    except Exception as error:
        print(f"Migration failed: {error}", file=sys.stderr)
        return 1

    print(f"SQLite backup: {result['backup']}")
    if result["dry_run"]:
        print("Dry run complete. No PostgreSQL rows were copied.")
    else:
        print(f"PostgreSQL transfer complete: {result['copied_rows']} rows copied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
