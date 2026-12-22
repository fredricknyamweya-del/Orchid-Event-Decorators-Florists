import os
import secrets
import shutil
import sys
import tempfile
import time
from pathlib import Path

import bcrypt
import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
TEST_DATA_DIR = Path(tempfile.mkdtemp(prefix="orchid-backend-tests-"))
sys.path.insert(0, str(BACKEND_DIR))

os.environ.update(
	SECRET_KEY=secrets.token_urlsafe(48),
	ADMIN_EMAIL="test-admin@example.test",
	ADMIN_PASSWORD_HASH=bcrypt.hashpw(
		b"Stage7-Test-Password!",
		bcrypt.gensalt(rounds=4),
	).decode("utf-8"),
	DATABASE_URL="sqlite+pysqlite:///file:orchid_test?mode=memory&cache=shared&uri=true",
	FRONTEND_ORIGIN="http://localhost:5173",
	UPLOAD_DIR=str(TEST_DATA_DIR / "uploads"),
)

from alembic.config import Config
from sqlalchemy import delete, text

from alembic import command
from app.core import rate_limit
from app.core.database import Base, SessionLocal, engine
from app.main import create_app
from app.models.product import Product


@pytest.fixture(scope="session", autouse=True)
def migrated_database():
	alembic_config = Config(str(BACKEND_DIR / "alembic.ini"))
	with engine.begin() as connection:
		alembic_config.attributes["connection"] = connection
		command.upgrade(alembic_config, "head")
		yield
		command.downgrade(alembic_config, "base")
	engine.dispose()
	shutil.rmtree(TEST_DATA_DIR, ignore_errors=True)


@pytest.fixture
def client(migrated_database):
	with engine.connect() as connection:
		connection.execute(text("PRAGMA foreign_keys=OFF"))
		for table in reversed(Base.metadata.sorted_tables):
			connection.execute(table.delete())
		connection.commit()
		connection.execute(text("PRAGMA foreign_keys=ON"))

	with rate_limit._attempts_lock:
		rate_limit._login_attempts.clear()
		rate_limit._last_cleanup = time.monotonic()

	app = create_app()
	app.config["TESTING"] = True
	app.config["PROPAGATE_EXCEPTIONS"] = False

	def test_server_error():
		raise RuntimeError("sensitive test exception")

	app.add_url_rule("/__test/server-error", view_func=test_server_error)
	return app.test_client()


@pytest.fixture
def admin_headers(client):
	response = client.post(
		"/api/auth/login",
		json={"email": "test-admin@example.test", "password": "Stage7-Test-Password!"},
		environ_overrides={"REMOTE_ADDR": "192.0.2.1"},
	)
	assert response.status_code == 200
	return {"X-CSRF-Token": response.get_json()["csrf_token"]}
