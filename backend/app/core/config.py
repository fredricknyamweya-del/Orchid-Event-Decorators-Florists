import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///./orchid.db"
SECRET_KEY = os.getenv("SECRET_KEY", "")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "")
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
UPLOAD_DIR = os.getenv("UPLOAD_DIR") or "uploads"


def validate_config() -> None:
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