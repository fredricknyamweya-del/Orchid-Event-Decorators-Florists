from pathlib import Path

from flask import Flask, send_from_directory
from flask_cors import CORS

from app.core.config import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD_HASH,
    FRONTEND_ORIGIN,
    SECRET_KEY,
    UPLOAD_DIR,
)
from app.core.database import Base, engine
from app.models.product import Product  # noqa: F401
from app.routers.auth import auth_bp
from app.routers.products import products_bp


def create_app() -> Flask:
    if not SECRET_KEY or not ADMIN_EMAIL or not ADMIN_PASSWORD_HASH:
        raise RuntimeError(
            "Set SECRET_KEY, ADMIN_EMAIL, and ADMIN_PASSWORD_HASH before starting the API."
        )

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    CORS(
        app,
        origins=[FRONTEND_ORIGIN],
        supports_credentials=True,
        methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.include_router(auth_router)
app.include_router(products_router)


@app.get("/health")
def health():
    return {"status": "ok"}