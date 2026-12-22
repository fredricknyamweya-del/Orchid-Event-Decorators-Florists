import sqlite3

from scripts import backup_database as backup_script
from scripts import restore_database as restore_script


def test_sqlite_backup_and_restore_round_trip(tmp_path, monkeypatch):
    source_path = tmp_path / "source.sqlite3"
    source = sqlite3.connect(source_path)
    source.execute("CREATE TABLE durable_record (value TEXT NOT NULL)")
    source.execute("INSERT INTO durable_record(value) VALUES ('persisted')")
    source.commit()
    source.close()

    monkeypatch.setattr(backup_script, "DATABASE_URL", f"sqlite:///{source_path}")
    backup_path = backup_script.backup_database(tmp_path / "backups")

    target_path = tmp_path / "restored.sqlite3"
    monkeypatch.setattr(restore_script, "DATABASE_URL", f"sqlite:///{target_path}")
    restore_script.restore_database(backup_path)

    restored = sqlite3.connect(target_path)
    value = restored.execute("SELECT value FROM durable_record").fetchone()[0]
    restored.close()
    assert value == "persisted"