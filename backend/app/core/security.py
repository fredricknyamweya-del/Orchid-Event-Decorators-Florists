import hmac
import secrets
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from functools import wraps
from typing import TypeVar

import jwt
from flask import jsonify, request

from app.core.config import ADMIN_EMAIL, SECRET_KEY

F = TypeVar("F", bound=Callable)
TOKEN_LIFETIME = timedelta(hours=8)


def create_access_token(email: str) -> str:
	issued_at = datetime.now(UTC)
	return jwt.encode(
		{
			"sub": email,
			"jti": secrets.token_urlsafe(32),
			"iat": issued_at,
			"exp": issued_at + TOKEN_LIFETIME,
		},
		SECRET_KEY,
		algorithm="HS256",
	)


def decode_access_token(token: str) -> dict:
	return jwt.decode(
		token,
		SECRET_KEY,
		algorithms=["HS256"],
		options={"require": ["sub", "iat", "exp"]},
	)


ADMIN_SESSION_COOKIE = "orchid_admin_session"
CSRF_COOKIE_NAME = "orchid_csrf"
CSRF_HEADER_NAME = "X-CSRF-Token"
_MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def create_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def revoke_access_token(token: str) -> None:
	payload = decode_access_token(token)
	from app.core.database import SessionLocal
	from app.models.identity import RevokedToken

	with SessionLocal() as db:
		db.add(RevokedToken(
			jti=payload["jti"],
			expires_at=datetime.fromtimestamp(payload["exp"], UTC),
		))
		db.commit()


def require_admin(view: F) -> F:
	@wraps(view)
	def wrapped(*args, **kwargs):
		token = request.cookies.get(ADMIN_SESSION_COOKIE)
		if not token:
			return jsonify(detail="Sign in required."), 401

		if request.method in _MUTATING_METHODS:
			csrf_cookie = request.cookies.get(CSRF_COOKIE_NAME)
			csrf_header = request.headers.get(CSRF_HEADER_NAME)
			if not csrf_cookie or not csrf_header:
				return jsonify(detail="CSRF verification failed."), 403
			cookie_bytes = csrf_cookie.encode("utf-8")
			header_bytes = csrf_header.encode("utf-8")
			if not hmac.compare_digest(cookie_bytes, header_bytes):
				return jsonify(detail="CSRF verification failed."), 403

		try:
			payload = decode_access_token(token)
			subject = payload["sub"]
			if not isinstance(subject, str) or not hmac.compare_digest(
				subject.encode("utf-8"), ADMIN_EMAIL.encode("utf-8")
			):
				raise jwt.InvalidTokenError("Invalid token subject")
			jti = payload.get("jti")
			if not isinstance(jti, str) or not jti:
				raise jwt.InvalidTokenError("Invalid token identifier")
			from sqlalchemy import select
			from app.core.database import SessionLocal
			from app.models.identity import RevokedToken
			with SessionLocal() as db:
				if db.scalar(select(RevokedToken.id).where(RevokedToken.jti == jti)):
					return jsonify(detail="Session expired. Sign in again."), 401
		except jwt.InvalidTokenError:
			return jsonify(detail="Session expired. Sign in again."), 401

		return view(*args, **kwargs)

	return wrapped  # type: ignore[return-value]
