import argparse
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy.engine import make_url

from app.core.config import DATABASE_URL
from scripts.backup_database import backup_database


def restore_database(source_path: Path) -> None:
    source_path = source_path.resolve()
    if not source_path.is_file() or source_path.name.endswith(".partial"):
        raise FileNotFoundError("Choose a completed database backup file.")

    url = make_url(DATABASE_URL)
    expected_suffix = ".sqlite3" if url.get_backend_name() == "sqlite" else ".dump"
    if source_path.suffix != expected_suffix:
        raise ValueError(f"This database requires a {expected_suffix} backup file.")
    if url.get_backend_name() == "sqlite":
        if not url.database or url.database == ":memory:":
            raise ValueError("Cannot restore a file backup into an in-memory SQLite database.")
        target_path = Path(url.database)
        if not target_path.is_absolute():
            target_path = Path.cwd() / target_path
        if target_path.is_file():
            backup_database()
        target_path.parent.mkdir(parents=True, exist_ok=True)
        source = sqlite3.connect(f"file:{source_path}?mode=ro", uri=True)
        target = sqlite3.connect(f"{target_path}.restore-partial")
        try:
            source.backup(target)
            result = target.execute("PRAGMA integrity_check").fetchone()
            if not result or result[0] != "ok":
                raise RuntimeError("Selected SQLite backup failed its integrity check.")
        finally:
            target.close()
            source.close()
        os.replace(f"{target_path}.restore-partial", target_path)
            os.chmod(target_path, 0o600)
        Path(f"{target_path}-wal").unlink(missing_ok=True)
        Path(f"{target_path}-shm").unlink(missing_ok=True)
    elif url.get_backend_name() == "postgresql":
        if shutil.which("pg_restore") is None:
            raise RuntimeError("pg_restore is required to restore PostgreSQL.")
        backup_database()
        database_url = url.set(drivername="postgresql", password=None).render_as_string(
            hide_password=False
        )
        subprocess.run(
            [
                "pg_restore",
                "--clean",
                "--if-exists",
                "--no-owner",
                "--exit-on-error",
                "--dbname",
                database_url,
                str(source_path),
            ],
            check=True,
            env={**os.environ, "PGPASSWORD": url.password or ""},
        )
    else:
        raise ValueError(f"Unsupported database type: {url.get_backend_name()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Restore a database from a local backup.")
    parser.add_argument("backup", type=Path)
    parser.add_argument(
        "--confirm-restore",
        action="store_true",
        help="Required because restoring replaces the current database contents.",
    )
    arguments = parser.parse_args()
    if not arguments.confirm_restore:
        parser.error("pass --confirm-restore to replace the configured database")
    try:
        restore_database(arguments.backup)
        print("Database restored. A pre-restore backup was created first.")
    except Exception as error:
        print(f"Database restore failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error