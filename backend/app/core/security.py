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


def require_admin(view: F) -> F:
	@wraps(view)
	def wrapped(*args, **kwargs):
		authorization = request.headers.get("Authorization", "")
		scheme, separator, token = authorization.partition(" ")
		if not separator or scheme.lower() != "bearer" or not token or " " in token:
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
