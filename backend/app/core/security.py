import hmac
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


def require_admin(view: F) -> F:
	@wraps(view)
	def wrapped(*args, **kwargs):
		authorization = request.headers.get("Authorization", "")
		scheme, separator, bearer_token = authorization.partition(" ")
		token = bearer_token if separator and scheme.lower() == "bearer" and bearer_token and " " not in bearer_token else None
		if token is None:
			token = request.cookies.get(ADMIN_SESSION_COOKIE)
		if not token:
			return jsonify(detail="Sign in required."), 401

		try:
			payload = decode_access_token(token)
			subject = payload["sub"]
			if not isinstance(subject, str) or not hmac.compare_digest(
				subject.encode("utf-8"), ADMIN_EMAIL.encode("utf-8")
			):
				raise jwt.InvalidTokenError("Invalid token subject")
		except jwt.InvalidTokenError:
			return jsonify(detail="Session expired. Sign in again."), 401

		return view(*args, **kwargs)

	return wrapped  # type: ignore[return-value]
