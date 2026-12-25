import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

root_env = Path(__file__).resolve().parents[3] / ".env"
load_dotenv(root_env)


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "")
    ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "")
    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
    UPLOAD_DIR = os.getenv("UPLOAD_DIR") or "uploads"
    IP_HASH_KEY = os.getenv("IP_HASH_KEY", "")
    ORDER_ENCRYPTION_KEY = os.getenv("ORDER_ENCRYPTION_KEY", "")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class Development(BaseConfig):
    SECRET_KEY = BaseConfig.SECRET_KEY or secrets.token_urlsafe(48)
    DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///instance/orchid_dev.db"


class Testing(BaseConfig):
    DATABASE_URL = os.getenv("TEST_DATABASE_URL") or "sqlite+pysqlite:///:memory:"


class Production(BaseConfig):
    DATABASE_URL = os.getenv("DATABASE_URL")

    def __init__(self):
        if not self.DATABASE_URL:
            raise RuntimeError("DATABASE_URL is required in production")
        if self.DATABASE_URL.startswith("sqlite:"):
            raise RuntimeError("SQLite is not allowed in production")


ENVIRONMENT = os.getenv("FLASK_ENV", "development").lower()
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "true" if ENVIRONMENT == "production" else "false").lower() == "true"
COOKIE_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax").lower()
if COOKIE_SAMESITE not in {"lax", "strict", "none"}:
    raise RuntimeError("COOKIE_SAMESITE must be lax, strict, or none.")
if ENVIRONMENT == "production" and COOKIE_SAMESITE == "none" and not COOKIE_SECURE:
    raise RuntimeError("Secure cookies are required when COOKIE_SAMESITE=none.")
CONFIG_CLASSES = {
    "development": Development,
    "testing": Testing,
    "production": Production,
}
CONFIG = CONFIG_CLASSES.get(ENVIRONMENT, Development)
DATABASE_URL = CONFIG.DATABASE_URL
SECRET_KEY = CONFIG.SECRET_KEY
ADMIN_EMAIL = CONFIG.ADMIN_EMAIL
ADMIN_PASSWORD_HASH = CONFIG.ADMIN_PASSWORD_HASH
FRONTEND_ORIGIN = CONFIG.FRONTEND_ORIGIN
UPLOAD_DIR = CONFIG.UPLOAD_DIR


def validate_config() -> None:
    if ENVIRONMENT != "production":
        if SECRET_KEY and len(SECRET_KEY) < 32:
            raise RuntimeError("SECRET_KEY must be at least 32 characters long.")
        return

    required_settings = {
        "SECRET_KEY": SECRET_KEY,
        "ADMIN_EMAIL": ADMIN_EMAIL,
        "ADMIN_PASSWORD_HASH": ADMIN_PASSWORD_HASH,
    }
    empty_settings = [name for name, value in required_settings.items() if not value.strip()]
    if empty_settings:
        names = ", ".join(empty_settings)
        raise RuntimeError(f"Missing required environment variable(s): {names}.")
    if len(SECRET_KEY) < 32:
        raise RuntimeError("SECRET_KEY must be at least 32 characters long.")
    if not COOKIE_SECURE:
        raise RuntimeError("COOKIE_SECURE must be true in production.")