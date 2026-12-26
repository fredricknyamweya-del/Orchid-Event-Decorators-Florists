import gzip
import struct
import xml.etree.ElementTree as ET
import zlib
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path

import jwt
import pytest
from sqlalchemy import select

from app.core import config
from app.core.database import SessionLocal
from app.core.config import ADMIN_EMAIL, SECRET_KEY
from app.core.security import SESSION_COOKIE_MAX_AGE, decode_access_token
from app.main import create_app
from app.models.business import DeliveryArea
from app.models.customers import Customer
from app.models.notifications import NotificationOutbox
from app.routers.products import detect_image_extension


def product(**overrides):
    result = {
        "id": "classic-red-roses",
        "name": "Classic Red Roses",
        "category": "bouquet",
        "price": 4500,
        "image": "/images/bouquets/classic-red-roses.jpg",
        "description": "A timeless gathering of red roses.",
        "includes": None,
    }
    result.update(overrides)
    return result


def png_bytes():
    def chunk(kind, data):
        crc = zlib.crc32(kind + data) & 0xFFFFFFFF
        return len(data).to_bytes(4, "big") + kind + data + crc.to_bytes(4, "big")

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\0\0\0\0\0"))
        + chunk(b"IEND", b"")
    )


def assert_error(response, status, code):
    assert response.status_code == status
    body = response.get_json()
    assert set(body) == {"error", "detail"}
    assert set(body["error"]) == {"code", "message", "details"}
    assert body["error"]["code"] == code
    assert isinstance(body["error"]["details"], list)
    assert body["detail"] == body["error"]["message"]
    return body


@pytest.mark.parametrize(
    ("setting", "value", "message"),
    [
        ("SECRET_KEY", "", "SECRET_KEY"),
        ("ADMIN_EMAIL", "", "ADMIN_EMAIL"),
        ("ADMIN_PASSWORD_HASH", "", "ADMIN_PASSWORD_HASH"),
        ("SECRET_KEY", "too-short", "at least 32 characters"),
    ],
)
def test_required_config_fails_fast(monkeypatch, setting, value, message):
    monkeypatch.setattr(config, "ENVIRONMENT", "production")
    monkeypatch.setattr(config, setting, value)
    with pytest.raises(RuntimeError, match=message):
        create_app()


def test_production_requires_secure_session_cookies(monkeypatch):
    monkeypatch.setattr(config, "ENVIRONMENT", "production")
    monkeypatch.setattr(config, "SECRET_KEY", "s" * 48)
    monkeypatch.setattr(config, "ADMIN_EMAIL", "admin@example.test")
    monkeypatch.setattr(config, "ADMIN_PASSWORD_HASH", "configured-hash")
    monkeypatch.setattr(config, "COOKIE_SECURE", False)
    with pytest.raises(RuntimeError, match="COOKIE_SECURE must be true"):
        create_app()


def test_health_and_unknown_route_error_shape(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}

    missing = client.get("/missing-route")
    assert missing.status_code == 404
    assert missing.mimetype == "text/html"


def test_review_submission_requires_admin_approval_before_publication(client):
    review_data = {
        "name": "Review Queue Customer",
        "rating": 5,
        "comment": "The floral arrangements were lovely and arrived right on time.",
    }

    submitted = client.post("/api/reviews", json=review_data)
    assert submitted.status_code == 201
    review_id = submitted.get_json()["id"]
    assert submitted.get_json()["status"] == "pending"

    public_before_approval = client.get("/api/reviews")
    assert public_before_approval.status_code == 200
    assert all(review["id"] != review_id for review in public_before_approval.get_json())

    unauthorized = client.get("/api/reviews/admin")
    assert unauthorized.status_code == 401

    login = client.post(
        "/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": "Stage7-Test-Password!"},
    )
    admin_headers = {"X-CSRF-Token": login.get_json()["csrf_token"]}
    admin_list = client.get("/api/reviews/admin", headers=admin_headers)
    assert any(review["id"] == review_id for review in admin_list.get_json())

    approved = client.patch(
        f"/api/reviews/{review_id}",
        json={"status": "approved"},
        headers=admin_headers,
    )
    assert approved.status_code == 200
    assert approved.get_json()["status"] == "approved"

    public_after_approval = client.get("/api/reviews")
    published = next(
        review for review in public_after_approval.get_json() if review["id"] == review_id
    )
    assert published["name"] == review_data["name"]
    assert published["text"] == review_data["comment"]


def test_review_submission_validates_fields(client):
    response = client.post(
        "/api/reviews",
        json={"name": "A", "rating": 6, "comment": "short"},
    )
    assert_error(response, 422, "validation_error")


def test_inquiry_is_saved_for_admin_follow_up(client, admin_headers):
    response = client.post(
        "/api/inquiries",
        json={
            "name": "Persistence Customer",
            "phone": "0712345689",
            "email": "customer@example.test",
            "occasion": "Wedding",
            "event_date": "2027-06-20",
            "venue": "Karen",
            "preferences": "Colours: ivory and blush",
            "details": "We need flowers and table decor for 80 guests.",
        },
    )
    assert response.status_code == 201
    inquiry_id = response.get_json()["id"]

    listing = client.get("/api/inquiries/admin", headers=admin_headers)
    inquiry = next(item for item in listing.get_json() if item["id"] == inquiry_id)
    assert inquiry["phone"] == "254712345689"
    assert inquiry["occasion"] == "Wedding"
    assert inquiry["status"] == "new"

    updated = client.patch(
        f"/api/inquiries/{inquiry_id}",
        json={"status": "contacted"},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.get_json()["status"] == "contacted"


def test_notification_consent_unsubscribe_and_admin_outbox(client, admin_headers):
    inquiry = client.post(
        "/api/inquiries",
        json={
            "name": "Consent Customer",
            "phone": "0712345689",
            "email": None,
            "occasion": "Birthday",
            "event_date": "2027-07-20",
            "venue": "Westlands",
            "preferences": "",
            "details": "Please prepare birthday flowers.",
            "marketing_opt_in": True,
        },
    )
    assert inquiry.status_code == 201

    with SessionLocal() as db:
        customer = db.scalar(select(Customer).where(Customer.phone == "254712345689"))
        assert customer.marketing_opt_in is True
        assert customer.consent_at is not None
        assert db.scalar(select(NotificationOutbox).where(NotificationOutbox.channel == "whatsapp")) is not None

    unsubscribe = client.post("/api/notifications/unsubscribe", json={"phone": "0712345689", "source": "stop_reply"})
    assert unsubscribe.status_code == 200

    with SessionLocal() as db:
        customer = db.scalar(select(Customer).where(Customer.phone == "254712345689"))
        assert customer.marketing_opt_in is False
        assert customer.unsubscribed_at is not None

    listing = client.get("/api/notifications/admin", headers=admin_headers)
    assert listing.status_code == 200
    assert isinstance(listing.get_json(), list)


def test_order_is_saved_with_server_calculated_prices(client, admin_headers):
    product_id = "persistent-order-product"
    created_product = client.post(
        "/api/products",
        json=product(id=product_id, name="Persistent Order Product", price=4500),
        headers=admin_headers,
    )
    assert created_product.status_code == 201
    with SessionLocal() as db:
        delivery_area = db.scalar(
            select(DeliveryArea).where(DeliveryArea.name == "Westlands")
        )
        if delivery_area is None:
            delivery_area = DeliveryArea(name="Westlands", fee_kes=800, is_active=True)
            db.add(delivery_area)
            db.commit()

    response = client.post(
        "/api/orders",
        json={
            "name": "Order Customer",
            "phone": "0712345690",
            "delivery_area": "Westlands",
            "card_message": "Happy birthday",
            "items": [{"id": product_id, "quantity": 2, "price": 1}],
        },
    )
    assert response.status_code == 201
    order = response.get_json()
    assert order["status"] == "new"
    assert order["subtotal"] == 9000
    assert order["public_ref"].startswith("OR-")

    listing = client.get("/api/orders/admin", headers=admin_headers)
    saved_order = next(item for item in listing.get_json() if item["id"] == order["id"])
    assert saved_order["items"] == [{"name": "Persistent Order Product", "price": 4500, "quantity": 2}]

    updated = client.patch(
        f"/api/orders/{order['id']}",
        json={"status": "confirmed"},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.get_json()["status"] == "confirmed"


def test_seo_unknown_and_admin_routes(client):
    unknown = client.get("/some-missing-page")
    assert unknown.status_code == 404
    assert unknown.mimetype == "text/html"
    assert b"noindex,nofollow" in unknown.data

    unknown_product = client.get("/flowers/does-not-exist")
    assert unknown_product.status_code == 404
    assert b"noindex,nofollow" in unknown_product.data

    admin = client.get("/admin/products")
    assert admin.status_code == 200
    assert b"noindex,nofollow" in admin.data
    assert admin.headers["X-Robots-Tag"] == "noindex,nofollow"


def test_robots_and_sitemap(client, admin_headers):
    robots = client.get("/robots.txt")
    assert robots.status_code == 200
    assert b"Disallow: /admin" in robots.data
    assert b"Disallow: /api" in robots.data
    assert b"Sitemap:" in robots.data

    created = client.post(
        "/api/products",
        json=product(id="seo-rose", name="SEO Rose"),
        headers=admin_headers,
    )
    assert created.status_code == 201

    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    assert sitemap.mimetype == "application/xml"
    root = ET.fromstring(sitemap.data)
    assert root.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
    assert b"/flowers/seo-rose" in sitemap.data
    assert b"/services/tents-and-decor" in sitemap.data
    assert b"/admin" not in sitemap.data
    assert b"/api" not in sitemap.data


def test_product_seo_escapes_database_text(client, admin_headers):
    created = client.post(
        "/api/products",
        json=product(
            id="escaped-rose",
            name='Rose <script>alert("x")</script>',
            description='Soft blooms &amp; "gift" </script><b>day</b>',
        ),
        headers=admin_headers,
    )
    assert created.status_code == 201

    response = client.get("/flowers/escaped-rose")
    assert response.status_code == 200
    assert b"&lt;script&gt;" in response.data
    assert b'<script type="application/ld+json">' in response.data
    assert b'<script>alert("x")</script>' not in response.data
    assert b"</script><b>" not in response.data
    assert rb"<\/script><b>" not in response.data


def test_seo_canonical_and_head_support(client):
    response = client.get("/flowers/unknown-rose")
    assert response.status_code == 404
    assert b'http://localhost:5173/flowers/unknown-rose' in response.data

    head = client.head("/")
    assert head.status_code == 200
    assert head.data == b""
    assert "text/html" not in head.headers["Content-Type"] or head.headers["Content-Type"].startswith("text/html")


def test_gzip_is_negotiated_for_large_text_responses(client):
    body = "Orchid flowers for thoughtful celebrations. " * 20
    client.application.add_url_rule(
        "/__test/compressible",
        view_func=lambda: body,
    )

    compressed = client.get(
        "/__test/compressible",
        headers={"Accept-Encoding": "gzip"},
    )
    assert compressed.headers["Content-Encoding"] == "gzip"
    assert gzip.decompress(compressed.data).decode("utf-8") == body
    assert "Accept-Encoding" in compressed.headers["Vary"]

    uncompressed = client.get("/__test/compressible")
    assert "Content-Encoding" not in uncompressed.headers
    assert "Accept-Encoding" in uncompressed.headers["Vary"]


def test_login_is_case_insensitive_and_sets_cookie_auth(client):
    response = client.post(
        "/api/auth/login",
        json={"email": ADMIN_EMAIL.upper(), "password": "Stage7-Test-Password!"},
        environ_overrides={"REMOTE_ADDR": "192.0.2.5"},
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["ok"] is True
    assert isinstance(body["csrf_token"], str)
    assert body["csrf_token"]
    assert "access_token" not in body
    set_cookie_headers = "\n".join(response.headers.getlist("Set-Cookie"))
    assert "orchid_csrf" in set_cookie_headers
    assert "orchid_admin_session" in response.headers.get("Set-Cookie", "")
    assert "HttpOnly" in response.headers.get("Set-Cookie", "")
    assert "SameSite=Lax" in response.headers.get("Set-Cookie", "")
    assert "Path=/" in response.headers.get("Set-Cookie", "")
    assert f"Max-Age={SESSION_COOKIE_MAX_AGE}" in response.headers.get("Set-Cookie", "")
    initial_token = client.get_cookie("orchid_admin_session").value
    initial_claims = decode_access_token(initial_token)
    assert initial_claims["exp"] - initial_claims["iat"] == SESSION_COOKIE_MAX_AGE
    current_admin = client.get(
        "/api/auth/me",
    )
    assert current_admin.status_code == 200
    assert current_admin.get_json() == {
        "email": ADMIN_EMAIL,
        "csrf_token": body["csrf_token"],
    }
    assert current_admin.headers["Cache-Control"] == "no-store"
    assert f"Max-Age={SESSION_COOKIE_MAX_AGE}" in current_admin.headers.get("Set-Cookie", "")
    refreshed_claims = decode_access_token(client.get_cookie("orchid_admin_session").value)
    assert refreshed_claims["jti"] == initial_claims["jti"]

    cookie_admin = client.get("/api/auth/me")
    assert cookie_admin.status_code == 200
    assert cookie_admin.get_json() == {
        "email": ADMIN_EMAIL,
        "csrf_token": body["csrf_token"],
    }

    old_session_cookie = client.get_cookie("orchid_admin_session").value
    logout = client.post(
        "/api/auth/logout",
        headers={"X-CSRF-Token": body["csrf_token"]},
    )
    assert logout.status_code == 200
    assert "Max-Age=0" in logout.headers.get("Set-Cookie", "")
    assert_error(client.get("/api/auth/me"), 401, "unauthorized")
    client.set_cookie("orchid_admin_session", old_session_cookie)
    assert_error(client.get("/api/auth/me"), 401, "unauthorized")


def test_admin_activity_renews_an_aging_session(client):
    login = client.post(
        "/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": "Stage7-Test-Password!"},
    )
    assert login.status_code == 200
    initial_claims = decode_access_token(client.get_cookie("orchid_admin_session").value)
    old_issued_at = int(datetime.now(UTC).timestamp()) - 600
    aging_token = jwt.encode(
        {
            "sub": ADMIN_EMAIL,
            "jti": initial_claims["jti"],
            "iat": old_issued_at,
            "exp": old_issued_at + SESSION_COOKIE_MAX_AGE,
        },
        SECRET_KEY,
        algorithm="HS256",
    )
    client.set_cookie("orchid_admin_session", aging_token)

    activity = client.get("/api/auth/me")

    assert activity.status_code == 200
    refreshed_claims = decode_access_token(client.get_cookie("orchid_admin_session").value)
    assert refreshed_claims["jti"] == initial_claims["jti"]
    assert refreshed_claims["exp"] - refreshed_claims["iat"] == SESSION_COOKIE_MAX_AGE
    assert refreshed_claims["exp"] > old_issued_at + SESSION_COOKIE_MAX_AGE


def test_cookie_mutations_require_matching_csrf_token(client):
    login = client.post(
        "/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": "Stage7-Test-Password!"},
    )
    csrf_token = login.get_json()["csrf_token"]

    missing = client.patch("/api/reviews/1", json={"status": "approved"})
    wrong = client.patch(
        "/api/reviews/1",
        json={"status": "approved"},
        headers={"X-CSRF-Token": "wrong-token"},
    )

    assert missing.status_code == 403
    assert wrong.status_code == 403
    assert_error(missing, 403, "csrf_error")
    assert_error(wrong, 403, "csrf_error")

    assert csrf_token


def test_wrong_email_and_password_have_identical_response(client, monkeypatch):
    import app.routers.auth as auth_router

    calls = []
    original_checkpw = auth_router.bcrypt.checkpw

    def checked(password, password_hash):
        calls.append(True)
        return original_checkpw(password, password_hash)

    monkeypatch.setattr(auth_router.bcrypt, "checkpw", checked)
    wrong_email = client.post(
        "/api/auth/login",
        json={"email": "wrong@example.test", "password": "Stage7-Test-Password!"},
        environ_overrides={"REMOTE_ADDR": "192.0.2.6"},
    )
    wrong_password = client.post(
        "/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": "wrong-password"},
        environ_overrides={"REMOTE_ADDR": "192.0.2.7"},
    )
    assert calls == [True, True]
    assert_error(wrong_email, 401, "unauthorized")
    assert wrong_email.get_json() == wrong_password.get_json()


def test_protected_route_rejects_missing_bearer_demo_expired_and_invalid_tokens(client):
    assert_error(client.get("/api/auth/me"), 401, "unauthorized")
    assert_error(
        client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer orchid-demo:test@example.test"},
        ),
        401,
        "unauthorized",
    )

    expired = jwt.encode(
        {
            "sub": ADMIN_EMAIL,
            "iat": datetime.now(UTC) - timedelta(hours=9),
            "exp": datetime.now(UTC) - timedelta(hours=1),
        },
        SECRET_KEY,
        algorithm="HS256",
    )
    assert_error(
        client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired}"}),
        401,
        "unauthorized",
    )
    assert_error(
        client.get("/api/auth/me", headers={"Authorization": "Bearer malformed"}),
        401,
        "unauthorized",
    )


def test_login_rate_limit_returns_retry_after(client):
    responses = [
        client.post(
            "/api/auth/login",
            json={"email": "wrong@example.test", "password": "wrong"},
            environ_overrides={"REMOTE_ADDR": "198.51.100.40"},
        )
        for _ in range(6)
    ]
    assert [response.status_code for response in responses] == [401] * 5 + [429]
    assert_error(responses[-1], 429, "rate_limited")
    assert int(responses[-1].headers["Retry-After"]) > 0


def test_product_create_location_duplicate_update_delete_and_order(client, admin_headers):
    first = client.post("/api/products", json=product(id="rose-z"), headers=admin_headers)
    second = client.post(
        "/api/products", json=product(id="rose-a", name="Other Roses"), headers=admin_headers
    )
    assert first.status_code == 201
    assert first.headers["Location"] == "/api/products/rose-z"
    assert first.headers["Cache-Control"] == "no-store"
    assert second.status_code == 201
    assert_error(client.post("/api/products", json=product(id="rose-z"), headers=admin_headers), 409, "conflict")

    listing = client.get("/api/products")
    assert listing.status_code == 200
    assert [item["id"] for item in listing.get_json()] == ["rose-z", "rose-a"]
    assert listing.headers["Cache-Control"] == "public, max-age=60"

    updated = client.put(
        "/api/products/rose-z",
        json=product(id="rose-z", name=" Updated Roses "),
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.get_json()["name"] == "Updated Roses"
    assert_error(
        client.put(
            "/api/products/rose-z",
            json=product(id="changed-id"),
            headers=admin_headers,
        ),
        422,
        "validation_error",
    )
    assert_error(
        client.put("/api/products/missing", json=product(), headers=admin_headers),
        404,
        "not_found",
    )
    deleted = client.delete("/api/products/rose-z", headers=admin_headers)
    assert deleted.status_code == 204 and deleted.data == b""
    assert_error(client.delete("/api/products/missing", headers=admin_headers), 404, "not_found")


def test_product_validation_rejects_every_invalid_field(client, admin_headers):
    base = product()
    invalid_cases = [
        ({**base, "id": "x"}, "id"),
        ({**base, "id": "a" * 81}, "id"),
        ({**base, "id": "Upper-case"}, "id"),
        ({**base, "id": "images"}, "id"),
        ({**base, "name": "x"}, "name"),
        ({**base, "name": "n" * 121}, "name"),
        ({**base, "category": "other"}, "category"),
        ({**base, "price": "4500"}, "price"),
        ({**base, "price": 4500.0}, "price"),
        ({**base, "price": True}, "price"),
        ({**base, "price": -1}, "price"),
        ({**base, "price": 10_000_001}, "price"),
        ({**base, "image": ""}, "image"),
        ({**base, "image": "i" * 501}, "image"),
        ({**base, "image": "https://untrusted.example/photo.jpg"}, "image"),
        ({**base, "image": "/uploads/../../secret"}, "image"),
        ({**base, "description": "x"}, "description"),
        ({**base, "description": "d" * 501}, "description"),
        ({**base, "includes": "not-an-array"}, "includes"),
        ({**base, "includes": ["x"] * 13}, "includes"),
        ({**base, "includes": [""]}, "includes[0]"),
        ({**base, "includes": ["x" * 121]}, "includes[0]"),
        ({**base, "includes": [1]}, "includes[0]"),
        ({**base, "extra": "unknown"}, "extra"),
    ]
    for body, field in invalid_cases:
        response = client.post("/api/products", json=body, headers=admin_headers)
        error = assert_error(response, 422, "validation_error")
        assert any(detail["field"] == field for detail in error["error"]["details"])

    missing = {key: value for key, value in base.items() if key != "image"}
    error = assert_error(
        client.post("/api/products", json=missing, headers=admin_headers),
        422,
        "validation_error",
    )
    assert any(detail["field"] == "image" for detail in error["error"]["details"])


def test_package_and_bouquet_includes(client, admin_headers):
    package = client.post(
        "/api/products",
        json=product(id="package-includes", category="package", includes=["Chocolate", "Candles"]),
        headers=admin_headers,
    )
    assert package.status_code == 201
    assert package.get_json()["includes"] == ["Chocolate", "Candles"]

    bouquet = client.post(
        "/api/products",
        json=product(id="bouquet-no-includes", category="bouquet", includes=None),
        headers=admin_headers,
    )
    assert bouquet.status_code == 201
    assert bouquet.get_json()["includes"] is None

    invalid_bouquet = client.post(
        "/api/products",
        json=product(id="invalid-bouquet", category="bouquet", includes=["Chocolate"]),
        headers=admin_headers,
    )
    assert invalid_bouquet.status_code == 422
    assert "Bouquets cannot have package items" in str(invalid_bouquet.get_json())


def test_product_trims_strings_and_accepts_boundary_values(client, admin_headers):
    response = client.post(
        "/api/products",
        json=product(
            id=" product-boundary ",
            name=" Boundary product ",
            price=10_000_000,
            image=" /uploads/item.png ",
            description=" Valid description ",
            category="package",
            includes=[" Included item "],
        ),
        headers=admin_headers,
    )
    assert response.status_code == 201
    assert response.get_json() == {
        "id": "product-boundary",
        "name": "Boundary product",
        "category": "package",
        "price": 10_000_000,
        "image": "/uploads/item.png",
        "description": "Valid description",
        "includes": ["Included item"],
    }
    minimums = client.post(
        "/api/products",
        json=product(
            id="ab",
            name="ab",
            category="package",
            price=0,
            image="/images/x.png",
            description="ab",
            includes=[],
        ),
        headers=admin_headers,
    )
    assert minimums.status_code == 201
    assert minimums.get_json()["includes"] == []

    maximums = client.post(
        "/api/products",
        json=product(
            id="a" * 80,
            name="n" * 120,
            category="package",
            price=10_000_000,
            image="/images/" + "i" * 492,
            description="d" * 500,
            includes=["i" * 120] * 12,
        ),
        headers=admin_headers,
    )
    assert maximums.status_code == 201
    assert len(maximums.get_json()["includes"]) == 12


def test_cors_headers_and_security_headers(client):
    for origin in ("http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:4173"):
        response = client.options(
            "/api/products",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Authorization, Content-Type",
            },
        )
        assert response.headers["Access-Control-Allow-Origin"] == origin
        assert response.headers["Access-Control-Allow-Credentials"] == "true"
        assert "OPTIONS" in response.headers["Access-Control-Allow-Methods"]
        assert "Authorization" in response.headers["Access-Control-Allow-Headers"]
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"

    disallowed = client.get("/health", headers={"Origin": "https://untrusted.example"})
    assert "Access-Control-Allow-Origin" not in disallowed.headers


def test_production_cors_only_allows_configured_origin(monkeypatch):
    import app.main as app_main

    monkeypatch.setattr(app_main, "ENVIRONMENT", "production")
    monkeypatch.setattr(app_main, "FRONTEND_ORIGIN", "https://orchid.example")
    production_client = app_main.create_app().test_client()

    allowed = production_client.get("/health", headers={"Origin": "https://orchid.example"})
    assert allowed.headers["Access-Control-Allow-Origin"] == "https://orchid.example"

    local = production_client.get("/health", headers={"Origin": "http://localhost:5173"})
    assert "Access-Control-Allow-Origin" not in local.headers


def test_error_shapes_and_auth_no_store(client):
    server_error = client.get("/__test/server-error")
    assert_error(server_error, 500, "server_error")
    assert "sensitive test exception" not in server_error.get_data(as_text=True)
    login = client.post(
        "/api/auth/login",
        json={"email": "bad@example.test", "password": "bad"},
        environ_overrides={"REMOTE_ADDR": "192.0.2.80"},
    )
    assert_error(login, 401, "unauthorized")
    assert login.headers["Cache-Control"] == "no-store"


def test_upload_content_size_serving_and_cleanup(client, admin_headers):
    for product_id, image in (
        ("external-image", "https://untrusted.example/pixel.png"),
        ("traversal-image", "/uploads/../../instance/orchid_dev.db"),
        ("missing-image", "/uploads/missing.png"),
    ):
        rejected = client.post(
            "/api/products",
            json=product(id=product_id, image=image),
            headers=admin_headers,
        )
        assert rejected.status_code == 422

    good = client.post(
        "/api/products/images",
        data={"image": (BytesIO(png_bytes()), "renamed.exe", "application/octet-stream")},
        headers=admin_headers,
    )
    assert good.status_code == 201
    image_path = good.get_json()["image"]
    assert image_path.startswith("/uploads/") and image_path.endswith(".png")
    served = client.get(image_path)
    assert served.status_code == 200
    assert served.headers["X-Content-Type-Options"] == "nosniff"

    base_png = png_bytes()
    text_data_length = 5 * 1024 * 1024 - len(base_png) - 12
    text_data = b"k\0" + b"x" * (text_data_length - 2)
    crc = zlib.crc32(b"tEXt" + text_data) & 0xFFFFFFFF
    text_chunk = (
        len(text_data).to_bytes(4, "big")
        + b"tEXt"
        + text_data
        + crc.to_bytes(4, "big")
    )
    exact_limit_png = base_png[:-12] + text_chunk + base_png[-12:]
    assert len(exact_limit_png) == 5 * 1024 * 1024
    at_limit = client.post(
        "/api/products/images",
        data={"image": (BytesIO(exact_limit_png), "exact-limit.png", "image/png")},
        headers=admin_headers,
    )
    assert at_limit.status_code == 201

    corrupt = client.post(
        "/api/products/images",
        data={"image": (BytesIO(b"MZ invalid executable"), "fake.png", "image/png")},
        headers=admin_headers,
    )
    assert_error(corrupt, 415, "unsupported_media_type")
    oversized = client.post(
        "/api/products/images",
        data={
            "image": (
                BytesIO(b"x" * (5 * 1024 * 1024 + 1)),
                "large.png",
                "image/png",
            )
        },
        headers=admin_headers,
    )
    assert_error(oversized, 413, "payload_too_large")

    upload_dir = Path(__import__("os").environ["UPLOAD_DIR"])
    shared = upload_dir / "shared.png"
    shared.write_bytes(png_bytes())
    for product_id in ("shared-one", "shared-two"):
        result = client.post(
            "/api/products",
            json=product(id=product_id, image="/uploads/shared.png"),
            headers=admin_headers,
        )
        assert result.status_code == 201
    assert client.put(
        "/api/products/shared-one",
        json=product(id="shared-one", image="/images/replacement.png"),
        headers=admin_headers,
    ).status_code == 200
    assert shared.exists()
    assert client.put(
        "/api/products/shared-two",
        json=product(id="shared-two", image="/images/replacement.png"),
        headers=admin_headers,
    ).status_code == 200
    assert not shared.exists()

    orphan = upload_dir / "orphan.gif"
    orphan.write_bytes(png_bytes())
    assert client.post(
        "/api/products",
        json=product(id="orphan-product", image="/uploads/orphan.gif"),
        headers=admin_headers,
    ).status_code == 201
    assert client.delete("/api/products/orphan-product", headers=admin_headers).status_code == 204
    assert not orphan.exists()


def test_s3_upload_is_verified_finalized_and_attached_to_product(client, admin_headers, monkeypatch):
    from app.routers import products as products_router

    monkeypatch.setattr(products_router, "MEDIA_STORAGE_PROVIDER", "s3")
    monkeypatch.setattr(products_router, "CDN_BASE_URL", "https://cdn.example.test")
    monkeypatch.setattr(products_router.media_storage, "CDN_BASE_URL", "https://cdn.example.test")
    saved_uploads = []
    deleted_uploads = []
    deleted_assets = []
    staged = {}

    def create_upload_form(key, mime_type, max_bytes, expires_in):
        staged["key"] = key
        staged["mime_type"] = mime_type
        assert max_bytes == 5 * 1024 * 1024
        assert expires_in >= 60
        return {"url": "https://upload.example.test/", "fields": {"key": key, "Content-Type": mime_type}}

    monkeypatch.setattr(products_router.media_storage, "create_upload_form", create_upload_form)
    monkeypatch.setattr(
        products_router.media_storage,
        "read_staged_object",
        lambda key, _max_bytes: (png_bytes(), "image/png") if key == staged["key"] else (b"", None),
    )
    monkeypatch.setattr(
        products_router.media_storage,
        "store_public_object",
        lambda key, contents, mime_type, checksum: saved_uploads.append((key, contents, mime_type, checksum)),
    )
    monkeypatch.setattr(products_router.media_storage, "delete_staged_object", deleted_uploads.append)
    monkeypatch.setattr(products_router.media_storage, "delete_public_object", deleted_assets.append)

    intent = client.post(
        "/api/products/images",
        json={"mimeType": "image/png", "sizeBytes": len(png_bytes())},
        headers=admin_headers,
    )
    assert intent.status_code == 201
    upload_id = intent.get_json()["uploadId"]
    assert intent.get_json()["uploadUrl"] == "https://upload.example.test/"
    assert staged["key"] == f"staging/{upload_id}"

    completed = client.post(
        f"/api/products/images/{upload_id}/complete",
        json={},
        headers=admin_headers,
    )
    assert completed.status_code == 200
    image_url = completed.get_json()["image"]
    assert image_url.startswith("https://cdn.example.test/products/")
    assert completed.get_json()["width"] == 1
    assert len(saved_uploads) == 1
    assert deleted_uploads == [staged["key"]]

    product_response = client.post(
        "/api/products",
        json=product(id="s3-product", image=image_url),
        headers=admin_headers,
    )
    assert product_response.status_code == 201
    assert product_response.get_json()["image"] == image_url

    repeated = client.post(
        f"/api/products/images/{upload_id}/complete",
        json={},
        headers=admin_headers,
    )
    assert repeated.status_code == 200
    assert len(saved_uploads) == 1

    removed = client.delete("/api/products/s3-product", headers=admin_headers)
    assert removed.status_code == 204
    assert deleted_assets == [saved_uploads[0][0]]


def test_image_magic_byte_detector_supports_all_formats():
    webp = b"RIFF" + (12).to_bytes(4, "little") + b"WEBPVP8 " + (0).to_bytes(4, "little")
    gif = b"GIF89a" + b"\0" * 8 + b";"
    assert detect_image_extension(png_bytes()) == ".png"
    assert detect_image_extension(b"\xff\xd8\xffimage\xff\xd9") == ".jpg"
    assert detect_image_extension(webp) == ".webp"
    assert detect_image_extension(gif) == ".gif"
    assert detect_image_extension(b"not an image") is None