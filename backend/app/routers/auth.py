import hmac
import re

import bcrypt
from flask import Blueprint, jsonify, request

from app.core.config import ADMIN_EMAIL, ADMIN_PASSWORD_HASH
from app.core.rate_limit import login_rate_limit
from app.core.security import create_access_token, require_admin

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/login")
@login_rate_limit
def login():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(detail="A JSON request body is required."), 422

    email = body.get("email")
    password = body.get("password")
    if not isinstance(email, str) or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        return jsonify(detail="A valid email address is required."), 422
    if not isinstance(password, str):
        return jsonify(detail="A password is required."), 422

    email_matches = hmac.compare_digest(email.casefold(), ADMIN_EMAIL.casefold())
    try:
        password_matches = bcrypt.checkpw(
            password.encode("utf-8"), ADMIN_PASSWORD_HASH.encode("utf-8")
        )
    except ValueError:
        password_matches = False

    if not email_matches or not password_matches:
        return jsonify(detail="The email or password is incorrect."), 401

    token = create_access_token(ADMIN_EMAIL)
    return jsonify(access_token=token, token_type="bearer")


@auth_bp.get("/me")
@require_admin
def current_admin():
    return jsonify(email=ADMIN_EMAIL)