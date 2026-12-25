import hmac

import bcrypt
from flask import Blueprint, jsonify, make_response, request

from app.core.config import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD_HASH,
    COOKIE_SAMESITE,
    COOKIE_SECURE,
)
from app.core.rate_limit import login_rate_limit
from app.core.security import (
    ADMIN_SESSION_COOKIE,
    CSRF_COOKIE_NAME,
    SESSION_COOKIE_MAX_AGE,
    create_access_token,
    create_csrf_token,
    require_admin,
    revoke_access_token,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/login")
@login_rate_limit
def login():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(detail="A JSON request body is required."), 422

    email = body.get("email")
    password = body.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify(detail="Email and password are required."), 422

    email_matches = hmac.compare_digest(
        email.casefold().encode("utf-8"),
        ADMIN_EMAIL.casefold().encode("utf-8"),
    )
    try:
        password_matches = bcrypt.checkpw(
            password.encode("utf-8"), ADMIN_PASSWORD_HASH.encode("utf-8")
        )
    except ValueError:
        password_matches = False

    if not email_matches or not password_matches:
        return jsonify(detail="The email or password is incorrect."), 401

    token = create_access_token(ADMIN_EMAIL)
    csrf_token = create_csrf_token()
    response = make_response(jsonify(ok=True, csrf_token=csrf_token))
    response.set_cookie(
        ADMIN_SESSION_COOKIE,
        token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        max_age=SESSION_COOKIE_MAX_AGE,
        path="/",
    )
    response.set_cookie(
        CSRF_COOKIE_NAME,
        csrf_token,
        httponly=False,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        max_age=SESSION_COOKIE_MAX_AGE,
        path="/",
    )
    return response


@auth_bp.post("/logout")
@require_admin
def logout():
    revoke_access_token(request.cookies[ADMIN_SESSION_COOKIE])
    response = make_response(jsonify(ok=True))
    response.set_cookie(
        ADMIN_SESSION_COOKIE,
        "",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        max_age=0,
        expires=0,
        path="/",
    )
    response.set_cookie(
        CSRF_COOKIE_NAME,
        "",
        httponly=False,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        max_age=0,
        expires=0,
        path="/",
    )
    return response


@auth_bp.get("/me")
@require_admin
def current_admin():
    csrf_token = request.cookies.get(CSRF_COOKIE_NAME)
    if not csrf_token:
        csrf_token = create_csrf_token()
        response = make_response(jsonify(email=ADMIN_EMAIL, csrf_token=csrf_token))
        response.set_cookie(
            CSRF_COOKIE_NAME,
            csrf_token,
            httponly=False,
            secure=COOKIE_SECURE,
            samesite=COOKIE_SAMESITE,
            max_age=SESSION_COOKIE_MAX_AGE,
            path="/",
        )
        return response
    return jsonify(email=ADMIN_EMAIL, csrf_token=csrf_token)