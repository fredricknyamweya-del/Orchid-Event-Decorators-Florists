import os
import re
import shutil
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy.engine import make_url

from app.core.config import DATABASE_URL


def backup_database(backup_dir: Path | None = None) -> Path:
    url = make_url(DATABASE_URL)
    backup_dir = backup_dir or Path(os.getenv("BACKUP_DIR", "backups"))
    retention_days = int(os.getenv("BACKUP_RETENTION_DAYS", "30"))
    if retention_days < 1:
        raise ValueError("BACKUP_RETENTION_DAYS must be at least 1.")

    database_name = re.sub(r"[^A-Za-z0-9_-]+", "_", url.database or "orchid")
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    extension = ".sqlite3" if url.get_backend_name() == "sqlite" else ".dump"
    backup_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(backup_dir, 0o700)
    destination = backup_dir / f"orchid-{database_name}-{timestamp}{extension}"
    temporary = destination.with_suffix(destination.suffix + ".partial")

    try:
        if url.get_backend_name() == "sqlite":
            if not url.database or url.database == ":memory:":
                raise ValueError("Cannot back up an in-memory SQLite database.")
            source_path = Path(url.database)
            if not source_path.is_absolute():
                source_path = Path.cwd() / source_path
            if not source_path.is_file():
                raise FileNotFoundError(f"SQLite database not found: {source_path}")
            source = sqlite3.connect(f"file:{source_path.resolve()}?mode=ro", uri=True)
            target = sqlite3.connect(temporary)
            try:
                source.backup(target)
                result = target.execute("PRAGMA integrity_check").fetchone()
                if not result or result[0] != "ok":
                    raise RuntimeError("SQLite backup failed its integrity check.")
            finally:
                target.close()
                source.close()
        elif url.get_backend_name() == "postgresql":
            if shutil.which("pg_dump") is None:
                raise RuntimeError("pg_dump is required to back up PostgreSQL.")
            database_url = url.set(drivername="postgresql", password=None).render_as_string(
                hide_password=False
            )
            subprocess.run(
                ["pg_dump", "--format=custom", "--no-owner", "--file", str(temporary), "--dbname", database_url],
                check=True,
                env={**os.environ, "PGPASSWORD": url.password or ""},
            )
        else:
            raise ValueError(f"Unsupported database type: {url.get_backend_name()}")

        os.chmod(temporary, 0o600)
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise

    cutoff = datetime.now(UTC) - timedelta(days=retention_days)
    for existing in backup_dir.glob(f"orchid-{database_name}-*"):
        if existing == destination or not existing.is_file():
            continue
        modified = datetime.fromtimestamp(existing.stat().st_mtime, UTC)
        if modified < cutoff and (existing.suffix == extension or existing.name.endswith(f"{extension}.partial")):
            existing.unlink(missing_ok=True)
    return destination


if __name__ == "__main__":
    try:
        print(backup_database())
    except Exception as error:
        print(f"Database backup failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error