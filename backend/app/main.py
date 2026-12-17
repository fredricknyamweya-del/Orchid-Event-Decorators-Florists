import gzip
import hashlib
import re
from pathlib import Path

from flask import Flask, abort, jsonify, request, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from app.core.config import (
    FRONTEND_ORIGIN,
    UPLOAD_DIR,
    validate_config,
)
from app.core.logging import configure_logging
from app.routers.auth import auth_bp
from app.routers.products import products_bp

HTTP_ERROR_CODES = {
    400: ("validation_error", "The request could not be processed."),
    401: ("unauthorized", "Authentication is required."),
    404: ("not_found", "The requested resource was not found."),
    409: ("conflict", "The request conflicts with existing data."),
    413: ("payload_too_large", "The request payload is too large."),
    415: ("unsupported_media_type", "The request media type is not supported."),
    422: ("validation_error", "The request contains invalid data."),
    429: ("rate_limited", "Too many requests. Please try again later."),
}
HASHED_ASSET_PATTERN = re.compile(r"-[A-Za-z0-9_-]{8,}\.[^/]+$")
COMPRESSIBLE_CONTENT_TYPES = (
    "text/",
    "application/json",
    "application/javascript",
    "application/xml",
    "image/svg+xml",
)


def error_response(status: int, code: str, message: str, details=None):
    response = jsonify(
        error={
            "code": code,
            "message": message,
            "details": details if details is not None else [],
        },
        detail=message,
    )
    response.status_code = status
    return response


def create_app() -> Flask:
    validate_config()
    configure_logging()

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024 + 64 * 1024

    CORS(
        app,
        origins=[FRONTEND_ORIGIN],
        supports_credentials=True,
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.after_request
    def add_response_headers(response):
        if response.status_code >= 400 and not response.is_json:
            code, message = HTTP_ERROR_CODES.get(
                response.status_code,
                ("server_error", "The request could not be completed."),
            )
            normalized = error_response(response.status_code, code, message)
            response.set_data(normalized.get_data())
            response.content_type = normalized.content_type
        elif response.status_code >= 400:
            payload = response.get_json(silent=True)
            if isinstance(payload, dict) and "error" not in payload:
                fallback = HTTP_ERROR_CODES.get(
                    response.status_code,
                    ("server_error", "The request could not be completed."),
                )
                message = payload.get("detail")
                if not isinstance(message, str) or response.status_code == 500:
                    message = fallback[1]
                normalized = error_response(response.status_code, fallback[0], message)
                response.set_data(normalized.get_data())
                response.content_type = normalized.content_type

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        path = request.path
        if response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-cache"
        elif path.startswith("/assets/") and HASHED_ASSET_PATTERN.search(path):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"

        if path == "/api/auth" or path.startswith("/api/auth/") or path.startswith("/api/products") and request.method in {
            "POST",
            "PUT",
            "DELETE",
        }:
            response.headers["Cache-Control"] = "no-store"
        elif path == "/api/products" and request.method == "GET":
            response.headers["Cache-Control"] = "public, max-age=60"

        content_type = response.mimetype or ""
        is_compressible = any(
            content_type.startswith(prefix) for prefix in COMPRESSIBLE_CONTENT_TYPES
        )
        if is_compressible and response.status_code not in (204, 206, 304):
            response.vary.add("Accept-Encoding")
        accepts_gzip = request.accept_encodings.quality("gzip") or 0
        if (
            request.method == "GET"
            and accepts_gzip > 0
            and is_compressible
            and response.status_code not in (204, 206, 304)
            and not response.headers.get("Content-Encoding")
            and response.content_length is not None
            and response.content_length >= 500
        ):
            response.direct_passthrough = False
            body = response.get_data()
            compressed_body = gzip.compress(body, mtime=0)
            if len(compressed_body) < len(body):
                response.set_data(compressed_body)
                response.headers["Content-Encoding"] = "gzip"
                response.set_etag(hashlib.sha256(compressed_body).hexdigest())
        return response

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        status = error.code or 500
        code, message = HTTP_ERROR_CODES.get(
            status, ("server_error", "The request could not be completed.")
        )
        return error_response(status, code, message)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.error("Unhandled server error (%s)", type(error).__name__)
        return error_response(500, "server_error", "An unexpected server error occurred.")

    upload_directory = Path(UPLOAD_DIR)
    upload_directory.mkdir(parents=True, exist_ok=True)

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename: str):
        return send_from_directory(upload_directory, filename)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    frontend_directory = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if (frontend_directory / "index.html").is_file():

        @app.get("/")
        def frontend_index():
            return send_from_directory(frontend_directory, "index.html")

        @app.get("/<path:path>")
        def frontend_routes(path: str):
            route_path = path.strip("/")
            if any(
                route_path == reserved or route_path.startswith(f"{reserved}/")
                for reserved in ("api", "uploads", "health")
            ):
                abort(404)

            candidate = frontend_directory / path
            if candidate.is_file():
                return send_from_directory(frontend_directory, path)
            if route_path == "admin" or route_path.startswith("admin/"):
                return send_from_directory(frontend_directory, "index.html")
            abort(404)

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)

    return app


app = create_app()


