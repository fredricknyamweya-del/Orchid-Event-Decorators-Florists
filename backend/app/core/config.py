import os
import secrets
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

root_env = Path(__file__).resolve().parents[3] / ".env"
load_dotenv(root_env)


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "")
    ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "")
    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
    UPLOAD_DIR = os.getenv("UPLOAD_DIR") or "uploads"
    MEDIA_STORAGE_PROVIDER = os.getenv(
        "MEDIA_STORAGE_PROVIDER",
        "s3" if os.getenv("FLASK_ENV", "development").lower() == "production" else "local",
    ).lower()
    S3_REGION = os.getenv("S3_REGION") or os.getenv("AWS_REGION") or "us-east-1"
    S3_UPLOAD_BUCKET = os.getenv("S3_UPLOAD_BUCKET", "")
    S3_ASSET_BUCKET = os.getenv("S3_ASSET_BUCKET", "")
    S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "")
    CDN_BASE_URL = os.getenv("CDN_BASE_URL", "").rstrip("/")
    MEDIA_UPLOAD_TTL_SECONDS = int(os.getenv("MEDIA_UPLOAD_TTL_SECONDS", "300"))
    IP_HASH_KEY = os.getenv("IP_HASH_KEY", "")
    ORDER_ENCRYPTION_KEY = os.getenv("ORDER_ENCRYPTION_KEY", "")
    NOTIFICATION_WEBHOOK_SECRET = os.getenv("NOTIFICATION_WEBHOOK_SECRET", "")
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
MEDIA_STORAGE_PROVIDER = BaseConfig.MEDIA_STORAGE_PROVIDER
S3_REGION = BaseConfig.S3_REGION
S3_UPLOAD_BUCKET = BaseConfig.S3_UPLOAD_BUCKET
S3_ASSET_BUCKET = BaseConfig.S3_ASSET_BUCKET
S3_ENDPOINT_URL = BaseConfig.S3_ENDPOINT_URL
CDN_BASE_URL = BaseConfig.CDN_BASE_URL
MEDIA_UPLOAD_TTL_SECONDS = BaseConfig.MEDIA_UPLOAD_TTL_SECONDS
NOTIFICATION_WEBHOOK_SECRET = BaseConfig.NOTIFICATION_WEBHOOK_SECRET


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
    if MEDIA_STORAGE_PROVIDER != "s3":
        raise RuntimeError("MEDIA_STORAGE_PROVIDER must be 's3' in production.")
    if not S3_UPLOAD_BUCKET or not S3_ASSET_BUCKET:
        raise RuntimeError("S3_UPLOAD_BUCKET and S3_ASSET_BUCKET are required for production media storage.")
    cdn_url = urlsplit(CDN_BASE_URL)
    if cdn_url.scheme != "https" or not cdn_url.netloc or cdn_url.path not in {"", "/"} or cdn_url.query or cdn_url.fragment:
        raise RuntimeError("CDN_BASE_URL must be an HTTPS URL in production.")


if MEDIA_STORAGE_PROVIDER not in {"local", "s3"}:
    raise RuntimeError("MEDIA_STORAGE_PROVIDER must be 'local' or 's3'.")
if MEDIA_UPLOAD_TTL_SECONDS < 60 or MEDIA_UPLOAD_TTL_SECONDS > 900:
    raise RuntimeError("MEDIA_UPLOAD_TTL_SECONDS must be between 60 and 900.")
if MEDIA_STORAGE_PROVIDER == "s3" and (not S3_UPLOAD_BUCKET or not S3_ASSET_BUCKET or not CDN_BASE_URL):
    raise RuntimeError("S3 upload bucket, asset bucket, and CDN base URL are required for S3 storage.")