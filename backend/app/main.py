from pathlib import Path

from flask import Flask, abort, send_from_directory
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

    upload_directory = Path(UPLOAD_DIR)
    upload_directory.mkdir(parents=True, exist_ok=True)

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename: str):
        return send_from_directory(upload_directory, filename)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    Base.metadata.create_all(bind=engine)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)

    frontend_directory = Path(__file__).resolve().parents[2] / "frontend" / "dist"

    @app.get("/")
    @app.get("/<path:path>")
    def serve_spa(path: str = ""):
        if path.startswith("api/") or path.startswith("uploads/"):
            abort(404)

        if path:
            candidate = frontend_directory / path
            if candidate.is_file():
                return send_from_directory(frontend_directory, path)

        index_file = frontend_directory / "index.html"
        if index_file.is_file():
            return send_from_directory(frontend_directory, "index.html")
        return "Frontend build not found. Run npm run build in frontend/.", 404

    return app


app = create_app()


