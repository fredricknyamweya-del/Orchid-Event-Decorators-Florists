import math
import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable
from functools import wraps
from typing import TypeVar

from flask import jsonify, request

F = TypeVar("F", bound=Callable)
LOGIN_LIMIT = 5
LOGIN_WINDOW_SECONDS = 60
_login_attempts: dict[str, deque[float]] = defaultdict(deque)
_attempts_lock = threading.Lock()
_last_cleanup = time.monotonic()


def login_rate_limit(view: F) -> F:
	@wraps(view)
	def wrapped(*args, **kwargs):
		global _last_cleanup

		now = time.monotonic()
		client_ip = request.remote_addr or "unknown"
		with _attempts_lock:
			if now - _last_cleanup >= LOGIN_WINDOW_SECONDS:
				expired_ips = [
					ip
					for ip, timestamps in _login_attempts.items()
					if not timestamps or now - timestamps[-1] >= LOGIN_WINDOW_SECONDS
				]
				for ip in expired_ips:
					_login_attempts.pop(ip, None)
				_last_cleanup = now

			attempts = _login_attempts[client_ip]
			while attempts and now - attempts[0] >= LOGIN_WINDOW_SECONDS:
				attempts.popleft()

			if len(attempts) >= LOGIN_LIMIT:
				retry_after = max(
					1,
					math.ceil(LOGIN_WINDOW_SECONDS - (now - attempts[0])),
				)
				return (
					jsonify(detail="Too many login attempts. Please try again later."),
					429,
					{"Retry-After": str(retry_after)},
				)

			attempts.append(now)

		return view(*args, **kwargs)

	return wrapped  # type: ignore[return-value]
