import gzip
import hashlib
import html
import json
import re
import sys
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from pathlib import Path

from flask import Flask, abort, jsonify, make_response, request, send_from_directory
from flask_cors import CORS
from sqlalchemy import select
from sqlalchemy.exc import OperationalError, ProgrammingError
from werkzeug.exceptions import HTTPException

from app.core.config import (
    ENVIRONMENT,
    FRONTEND_ORIGIN,
    MEDIA_STORAGE_PROVIDER,
    UPLOAD_DIR,
    validate_config,
)
from app.core.logging import configure_logging
from app.core.constants import (
    ADDRESS,
    EMAIL,
    PHONE,
    SERVICES,
    SITE_NAME,
    SITE_URL,
    warn_missing_production_site_url,
)
from app.core.database import SessionLocal
from app.models.catalogue import Product, PackageItem, ProductImage
from app.models.media import MediaAsset
from app.routers.auth import auth_bp
from app.routers.inquiries import inquiries_bp
from app.routers.orders import orders_bp
from app.routers.products import products_bp
from app.routers.reviews import reviews_bp
from app.routers.notifications import notifications_bp

HTTP_ERROR_CODES = {
    400: ("validation_error", "The request could not be processed."),
    403: ("csrf_error", "CSRF verification failed."),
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

HOME_TITLE = f"Florist & Event Decor in Nairobi | {SITE_NAME}"
HOME_DESCRIPTION = (
    "Same-day flower delivery, bouquets, gift packages and event decor in "
    "Nairobi. Weddings, birthdays, AGMs and more. Order on WhatsApp."
)


def escape_attribute(value) -> str:
    return html.escape(str(value), quote=True)


def service_slug(title: str) -> str:
    return re.sub(r"^-|-+$", "", re.sub(r"[^a-z0-9]+", "-", title.lower().replace("&", "and")))


def absolute_url(path: str) -> str:
    return f"{SITE_URL}{path if path.startswith('/') else '/' + path}"


def json_ld_script(value: dict) -> str:
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    return f'<script type="application/ld+json">{payload}</script>'


def format_updated_at(value) -> str:
    if value is None:
        return datetime.now(UTC).strftime("%Y-%m-%d")
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=UTC)
        return value.astimezone(UTC).strftime("%Y-%m-%d")
    return str(value)[:10]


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
    maintenance_commands = {"purge", "anonymise", "orphan-files"}
    is_maintenance_command = bool(maintenance_commands.intersection(set(sys.argv)))
    if not is_maintenance_command:
        validate_config()
    configure_logging()
    warn_missing_production_site_url()

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024 + 64 * 1024

    from app.utils.serialization import serialize_value

    app.json.default = serialize_value

    def database_migration_error(error):
        message = str(error).lower()
        return "no such table" in message or "undefinedtable" in message

    @app.cli.command("purge")
    def purge():
        from sqlalchemy import delete
        from app.models.identity import RevokedToken, LoginAttempt, AuditLog
        from app.models.orders import AnalyticsEvent
        from app.models.notifications import NotificationOutbox
        now = datetime.now(UTC)
        try:
            with SessionLocal() as db:
                db.execute(delete(RevokedToken).where(RevokedToken.expires_at < now))
                db.execute(delete(LoginAttempt).where(LoginAttempt.created_at < now - timedelta(days=30)))
                db.execute(delete(NotificationOutbox).where(NotificationOutbox.status == "sent", NotificationOutbox.sent_at.is_not(None), NotificationOutbox.sent_at < now - timedelta(days=30)))
                db.execute(delete(AnalyticsEvent).where(AnalyticsEvent.created_at < now - timedelta(days=395)))
                db.execute(delete(AuditLog).where(AuditLog.created_at < now - timedelta(days=730)))
                db.commit()
        except (OperationalError, ProgrammingError) as error:
            if database_migration_error(error):
                print("Database is not migrated. Run: alembic upgrade head")
                return
            raise
        print("Retention purge complete")

    @app.cli.command("anonymise")
    def anonymise():
        from sqlalchemy import update
        from app.models.customers import Customer, Inquiry
        now = datetime.now(UTC)
        try:
            with SessionLocal() as db:
                db.execute(update(Inquiry).where(Inquiry.status == "closed", Inquiry.closed_at.is_not(None), Inquiry.closed_at < now - timedelta(days=730)).values(venue=None, preferences=None, details="Anonymised"))
                db.execute(update(Customer).where(Customer.anonymized_at.is_(None)).values(full_name="Deleted customer", phone=None, email=None, anonymized_at=now))
                db.commit()
        except (OperationalError, ProgrammingError) as error:
            if database_migration_error(error):
                print("Database is not migrated. Run: alembic upgrade head")
                return
            raise
        print("Anonymisation complete")

    @app.cli.command("orphan-files")
    def orphan_files():
        from sqlalchemy import or_, select
        from app.models.catalogue import ProductImage
        from app.models.content import Client, PortfolioItemMedia, Service, SiteSection
        from app.models.customers import InquiryMedia
        from app.models.media import MediaAsset, MediaUpload
        from app.models.seo import SeoMeta
        now = datetime.now(UTC)
        unattached_cutoff = now - timedelta(hours=24)
        expired_cutoff = now - timedelta(days=7)
        try:
            with SessionLocal() as db:
                uploads = db.scalars(
                    select(MediaUpload).where(
                        or_(
                            (MediaUpload.status != "completed") & (MediaUpload.expires_at < expired_cutoff),
                            (MediaUpload.status == "completed") & (MediaUpload.created_at < expired_cutoff),
                        )
                    )
                ).all()
                for upload in uploads:
                    if MEDIA_STORAGE_PROVIDER == "s3" and upload.status != "completed":
                        try:
                            from app.services.media_storage import delete_staged_object
                            delete_staged_object(upload.storage_key)
                        except Exception:
                            continue
                    db.delete(upload)

                assets = db.scalars(
                    select(MediaAsset).where(
                        or_(
                            MediaAsset.deleted_at.is_not(None),
                            MediaAsset.created_at < unattached_cutoff,
                        )
                    )
                ).all()
                removed = 0
                for asset in assets:
                    references = (
                        (ProductImage, ProductImage.media_asset_id),
                        (SiteSection, SiteSection.media_asset_id),
                        (Service, Service.media_asset_id),
                        (Client, Client.logo_media_asset_id),
                        (PortfolioItemMedia, PortfolioItemMedia.media_asset_id),
                        (InquiryMedia, InquiryMedia.media_asset_id),
                        (SeoMeta, SeoMeta.og_media_asset_id),
                    )
                    if any(
                        db.scalar(select(model).where(column == asset.id).limit(1))
                        for model, column in references
                    ):
                        continue
                    if asset.deleted_at is None:
                        asset.deleted_at = now
                    if asset.storage_provider == "local":
                        upload_root = Path(UPLOAD_DIR).resolve()
                        path = (upload_root / asset.storage_key.removeprefix("/uploads/")).resolve()
                        try:
                            path.relative_to(upload_root)
                        except ValueError:
                            continue
                        if path.is_file():
                            path.unlink(missing_ok=True)
                            removed += 1
                    elif asset.storage_provider == "s3":
                        try:
                            from app.services.media_storage import delete_public_object
                            delete_public_object(asset.storage_key)
                            removed += 1
                        except Exception:
                            continue
                db.commit()
        except (OperationalError, ProgrammingError) as error:
            if database_migration_error(error):
                print("Database is not migrated. Run: alembic upgrade head")
                return
            raise
        print(f"Removed {removed} orphan files")

    cors_origins = [FRONTEND_ORIGIN]
    if ENVIRONMENT != "production":
        cors_origins.append(re.compile(r"^http://(?:localhost|127\.0\.0\.1):\d+$"))

    CORS(
        app,
        origins=cors_origins,
        supports_credentials=True,
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
    )

    @app.after_request
    def add_response_headers(response):
        if response.status_code >= 400 and not response.is_json and response.mimetype != "text/html":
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

        if (
            path == "/api/auth"
            or path.startswith("/api/auth/")
            or path.startswith("/api/products/images")
            or path == "/api/inquiries/admin"
            or path == "/api/orders/admin"
            or path == "/api/reviews/admin"
            or (path.startswith("/api/inquiries") and request.method in {"POST", "PATCH"})
            or (path.startswith("/api/orders") and request.method in {"POST", "PATCH"})
            or (path.startswith("/api/reviews/") and request.method == "PATCH")
            or (
                path.startswith("/api/products")
                and request.method in {"POST", "PUT", "DELETE"}
            )
        ):
            response.headers["Cache-Control"] = "no-store"
        elif path == "/api/products" and request.method == "GET":
            response.headers["Cache-Control"] = "public, max-age=60"
        elif path == "/api/reviews" and request.method == "GET":
            response.headers["Cache-Control"] = "no-store"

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
        if status == 404 and not request.path.startswith("/api/"):
            if spa_shell.is_file():
                return render_spa(
                    f"Page not found | {SITE_NAME}",
                    "This page could not be found.",
                    request.path,
                    status=404,
                    robots="noindex,nofollow",
                )
            return make_response("<!doctype html><html><body>Not found</body></html>", 404)
        code, message = HTTP_ERROR_CODES.get(
            status, ("server_error", "The request could not be completed.")
        )
        return error_response(status, code, message)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.exception("Unhandled server error")
        return error_response(500, "server_error", "An unexpected server error occurred.")

    upload_directory = Path(UPLOAD_DIR).resolve()
    upload_directory.mkdir(parents=True, exist_ok=True)

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename: str):
        return send_from_directory(upload_directory, filename)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    frontend_directory = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    spa_shell = frontend_directory / "index.html"
    spa_head = ""
    spa_tail = ""
    shell_bytes = b""

    if spa_shell.is_file():
        shell_bytes = spa_shell.read_bytes()
        shell_text = shell_bytes.decode("utf-8")
        if "<!--SEO-->" in shell_text:
            spa_head, spa_tail = shell_text.split("<!--SEO-->", 1)
        elif "</head>" in shell_text:
            spa_head, spa_tail = shell_text.split("</head>", 1)
            spa_tail = "</head>" + spa_tail
        else:
            spa_head = shell_text
            spa_tail = ""

    def build_head_tags(
        title: str,
        description: str,
        path: str,
        image: str | None = None,
        page_type: str = "website",
        robots: str | None = None,
        json_ld: dict | None = None,
        image_width: int | None = None,
        image_height: int | None = None,
    ) -> str:
        canonical = absolute_url(path)
        og_image = absolute_url(image or "/og-default.jpg")
        tags = [
            f'<title>{escape_attribute(title)}</title>',
            f'<meta name="description" content="{escape_attribute(description)}">',
            f'<link rel="canonical" href="{escape_attribute(canonical)}">',
        ]
        if robots:
            tags.append(f'<meta name="robots" content="{escape_attribute(robots)}">')
        tags.extend([
            f'<meta property="og:type" content="{escape_attribute(page_type)}">',
            f'<meta property="og:title" content="{escape_attribute(title)}">',
            f'<meta property="og:description" content="{escape_attribute(description)}">',
            f'<meta property="og:url" content="{escape_attribute(canonical)}">',
            f'<meta property="og:image" content="{escape_attribute(og_image)}">',
            f'<meta property="og:site_name" content="{escape_attribute(SITE_NAME)}">',
            '<meta property="og:locale" content="en_KE">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:title" content="{escape_attribute(title)}">',
            f'<meta name="twitter:description" content="{escape_attribute(description)}">',
            f'<meta name="twitter:image" content="{escape_attribute(og_image)}">',
        ])
        if image_width and image_height:
            tags.extend([
                f'<meta property="og:image:width" content="{image_width}">',
                f'<meta property="og:image:height" content="{image_height}">',
            ])
        if json_ld:
            tags.append(json_ld_script(json_ld))
        return "\n".join(tags)

    def render_spa(
        title: str,
        description: str,
        path: str,
        status: int = 200,
        image: str | None = None,
        page_type: str = "website",
        robots: str | None = None,
        json_ld: dict | None = None,
        last_modified: datetime | None = None,
        image_width: int | None = None,
        image_height: int | None = None,
    ):
        if not spa_shell.is_file():
            abort(404)

        injected = build_head_tags(
            title,
            description,
            path,
            image,
            page_type,
            robots,
            json_ld,
            image_width,
            image_height,
        )
        if "<!--SEO-->" in (shell_text := spa_shell.read_text(encoding="utf-8") if False else ""):
            pass
        whole_shell = spa_head + spa_tail
        whole_shell = re.sub(r"<!--\s*SEO\s*-->", "", whole_shell, flags=re.I)
        whole_shell = re.sub(r"<!--\s*\[EDIT:[^>]*-->", "", whole_shell, flags=re.I)
        whole_shell = re.sub(r"<title>.*?</title>", "", whole_shell, flags=re.I | re.S)
        whole_shell = re.sub(
            r'<meta[^>]+(?:name="(?:description|robots|twitter:[^"]+)"|property="(?:og:[^"]+)")[^>]*>',
            "",
            whole_shell,
            flags=re.I,
        )
        whole_shell = re.sub(r'<link[^>]+rel="canonical"[^>]*>', "", whole_shell, flags=re.I)
        whole_shell = re.sub(
            r'<script[^>]+type="application/ld\+json"[^>]*>.*?</script>',
            "",
            whole_shell,
            flags=re.I | re.S,
        )
        if "</head>" in whole_shell:
            body = whole_shell.replace("</head>", f"{injected}\n</head>", 1)
        else:
            body = whole_shell

        response = make_response(body, status)
        response.mimetype = "text/html"
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        response.set_etag(digest)
        modified = last_modified or datetime.now(UTC)
        if modified.tzinfo is None:
            modified = modified.replace(tzinfo=UTC)
        response.headers["Last-Modified"] = format_datetime(modified.astimezone(UTC), usegmt=True)
        if robots:
            response.headers["X-Robots-Tag"] = robots
        return response.make_conditional(request)

    if spa_shell.is_file():
        @app.route("/robots.txt", methods=["GET", "HEAD"])
        def robots_txt():
            body = (
                "User-agent: *\n"
                "Disallow: /admin\n"
                "Disallow: /api\n\n"
                f"Sitemap: {SITE_URL}/sitemap.xml\n"
            )
            response = make_response(body)
            response.mimetype = "text/plain"
            return response

        @app.route("/sitemap.xml", methods=["GET", "HEAD"])
        def sitemap_xml():
            static_date = datetime.now(UTC)
            try:
                static_date = datetime.fromtimestamp(spa_shell.stat().st_mtime, UTC)
            except OSError:
                pass

            urls = [
                (absolute_url("/"), static_date),
            ]
            for service in SERVICES:
                urls.append((absolute_url(f"/services/{service_slug(service)}"), static_date))

            with SessionLocal() as db:
                products = db.scalars(select(Product).where(Product.deleted_at.is_(None), Product.status == "published").order_by(Product.created_at, Product.id)).all()
                for product in products:
                    urls.append((absolute_url(f"/flowers/{product.slug}"), product.updated_at or static_date))

            escape_xml = lambda value: html.escape(str(value), quote=True)
            xml_lines = [
                '<?xml version="1.0" encoding="UTF-8"?>',
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
            ]
            for url, updated in urls:
                xml_lines.extend([
                    "  <url>",
                    f"    <loc>{escape_xml(url)}</loc>",
                    f"    <lastmod>{format_updated_at(updated)}</lastmod>",
                    "  </url>",
                ])
            xml_lines.append("</urlset>")
            response = make_response("\n".join(xml_lines) + "\n")
            response.mimetype = "application/xml"
            return response

        @app.route("/", methods=["GET", "HEAD"])
        def frontend_index():
            return render_spa(
                HOME_TITLE,
                HOME_DESCRIPTION,
                "/",
                json_ld={
                    "@context": "https://schema.org",
                    "@type": "Florist",
                    "name": SITE_NAME,
                    "url": absolute_url("/"),
                    "telephone": PHONE,
                    "email": EMAIL,
                    "address": {
                        "@type": "PostalAddress",
                        "streetAddress": ADDRESS,
                        "addressLocality": "Nairobi",
                        "addressCountry": "KE",
                    },
                },
                image="/og-default.jpg",
                image_width=1200,
                image_height=630,
            )

        @app.route("/flowers/<slug>", methods=["GET", "HEAD"])
        def flower_detail(slug: str):
            with SessionLocal() as db:
                product = db.scalar(select(Product).where(Product.slug == slug, Product.deleted_at.is_(None), Product.status == "published"))
            if product is None:
                return render_spa(
                    f"Page not found | {SITE_NAME}",
                    "This page could not be found.",
                    f"/flowers/{slug}",
                    status=404,
                    robots="noindex,nofollow",
                )

            title_name = product.name
            suffix = f" | Flowers in Nairobi | {SITE_NAME}"
            title_name = title_name[: max(1, 60 - len(suffix))].rstrip()
            title = f"{title_name}{suffix}"
            description = product.description[:150]
            main_image_url = db.scalar(
                select(MediaAsset.storage_key)
                .join(ProductImage, ProductImage.media_asset_id == MediaAsset.id)
                .where(ProductImage.product_id == product.id)
                .order_by(ProductImage.sort_order)
                .limit(1)
            ) or ""
            if main_image_url.startswith("/uploads/"):
                uploaded_image = upload_directory / main_image_url.removeprefix("/uploads/")
                image = main_image_url if uploaded_image.is_file() else "/og-default.jpg"
            elif main_image_url.startswith("/images/"):
                image = main_image_url if (frontend_directory / main_image_url.lstrip("/")).is_file() else "/og-default.jpg"
            else:
                image = "/og-default.jpg"
            canonical = f"/flowers/{product.slug}"
            page_url = absolute_url(canonical)
            absolute_image = absolute_url(image)
            json_ld = {
                "@context": "https://schema.org",
                "@type": "Product",
                "name": product.name,
                "description": product.description,
                "image": absolute_image,
                "sku": product.slug,
                "brand": {"@type": "Brand", "name": SITE_NAME},
                "offers": {
                    "@type": "Offer",
                    "price": product.base_price_kes,
                    "priceCurrency": "KES",
                    "availability": "https://schema.org/InStock",
                    "url": page_url,
                },
            }
            image_width = 1200 if image == "/og-default.jpg" else None
            image_height = 630 if image == "/og-default.jpg" else None
            return render_spa(
                title,
                description,
                canonical,
                image=image,
                page_type="product",
                json_ld=json_ld,
                last_modified=product.updated_at,
                image_width=image_width,
                image_height=image_height,
            )

        @app.route("/services/<slug>", methods=["GET", "HEAD"])
        def service_detail(slug: str):
            service = next((item for item in SERVICES if service_slug(item) == slug), None)
            if service is None:
                return render_spa(
                    f"Page not found | {SITE_NAME}",
                    "This page could not be found.",
                    f"/services/{slug}",
                    status=404,
                    robots="noindex,nofollow",
                )

            suffix = f" in Nairobi | {SITE_NAME}"
            title_name = service[: max(1, 60 - len(suffix))].rstrip()
            return render_spa(
                f"{title_name}{suffix}",
                HOME_DESCRIPTION,
                f"/services/{slug}",
                image="/og-default.jpg",
                image_width=1200,
                image_height=630,
            )

        @app.route("/<path:path>", methods=["GET", "HEAD"])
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
            if not spa_shell.is_file():
                return error_response(404, "not_found", "The requested resource was not found.")
            if route_path == "assets" or route_path.startswith("assets/"):
                abort(404)
            if route_path == "admin" or route_path.startswith("admin/"):
                return render_spa(
                    f"{SITE_NAME} Admin",
                    f"{SITE_NAME} administration",
                    f"/{route_path}",
                    robots="noindex,nofollow",
                )
            return render_spa(
                f"Page not found | {SITE_NAME}",
                "This page could not be found.",
                f"/{route_path}",
                status=404,
                robots="noindex,nofollow",
            )

    app.register_blueprint(auth_bp)
    app.register_blueprint(inquiries_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(reviews_bp)
    app.register_blueprint(notifications_bp)

    return app


app = create_app()


