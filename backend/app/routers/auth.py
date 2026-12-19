import hmac

import bcrypt
from flask import Blueprint, jsonify, make_response, request

from app.core.config import ADMIN_EMAIL, ADMIN_PASSWORD_HASH, ENVIRONMENT
from app.core.rate_limit import login_rate_limit
from app.core.security import ADMIN_SESSION_COOKIE, create_access_token, require_admin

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
    response = make_response(jsonify(access_token=token, token_type="bearer"))
    response.set_cookie(
        ADMIN_SESSION_COOKIE,
        token,
        httponly=True,
        secure=ENVIRONMENT == "production",
        samesite="none" if ENVIRONMENT == "production" else "lax",
        max_age=8 * 60 * 60,
        path="/",
    )
    return response


@auth_bp.post("/logout")
def logout():
    response = make_response(jsonify(ok=True))
    response.set_cookie(
        ADMIN_SESSION_COOKIE,
        "",
        httponly=True,
        secure=ENVIRONMENT == "production",
        samesite="none" if ENVIRONMENT == "production" else "lax",
        max_age=0,
        expires=0,
        path="/",
    )
    return response


@auth_bp.get("/me")
@require_admin
def current_admin():
    return jsonify(email=ADMIN_EMAIL)