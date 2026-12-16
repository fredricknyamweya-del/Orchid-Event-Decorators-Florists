from datetime import datetime, timedelta, timezone
import hmac
import re

import bcrypt
import jwt
from flask import Blueprint, jsonify, request

from app.core.config import ADMIN_EMAIL, ADMIN_PASSWORD_HASH, SECRET_KEY

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def require_admin() -> str:
    authorization = request.headers.get("Authorization", "")
    scheme, separator, token = authorization.partition(" ")
    if not separator or scheme.lower() != "bearer" or not token:
        return (jsonify(detail="Sign in required."), 401)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        subject = payload.get("sub")
        if subject != ADMIN_EMAIL:
            raise ValueError("Invalid token subject")
        return subject
    except (jwt.PyJWTError, ValueError):
        return (jsonify(detail="Session expired. Sign in again."), 401)


@auth_bp.post("/login")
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

    email_matches = hmac.compare_digest(email.lower(), ADMIN_EMAIL.lower())
    try:
        password_matches = bcrypt.checkpw(
            password.encode("utf-8"), ADMIN_PASSWORD_HASH.encode("utf-8")
        )
    except ValueError:
        password_matches = False

    if not email_matches or not password_matches:
        return jsonify(detail="The email or password is incorrect."), 401

    token = jwt.encode(
        {
            "sub": ADMIN_EMAIL,
            "exp": datetime.now(timezone.utc) + timedelta(hours=8),
        },
        SECRET_KEY,
        algorithm="HS256",
    )
    return jsonify(access_token=token, token_type="bearer")


@auth_bp.get("/me")
def current_admin():
    admin = require_admin()
    if isinstance(admin, tuple):
        return admin
    return jsonify(email=admin)