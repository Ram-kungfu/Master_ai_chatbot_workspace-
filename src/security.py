"""Rate limiter + API key auth."""
import os
import time
from collections import defaultdict, deque
from threading import Lock
from typing import Optional

from .logger import get_logger

log = get_logger(__name__)


def _safe_int(val: str, default: int) -> int:
    try:
        return int(str(val).strip())
    except (ValueError, TypeError):
        return default


RATE_LIMIT_PER_MIN = _safe_int(os.environ.get("RATE_LIMIT_PER_MIN", "30"), 30)


class RateLimiter:
    def __init__(self, max_per_min: int = RATE_LIMIT_PER_MIN):
        self.max_per_min = max_per_min
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = time.time()
        with self._lock:
            q = self._hits[key]
            while q and now - q[0] > 60:
                q.popleft()
            if len(q) >= self.max_per_min:
                return False
            q.append(now)
            return True

    def reset(self, key: Optional[str] = None) -> None:
        with self._lock:
            if key is None:
                self._hits.clear()
            else:
                self._hits.pop(key, None)


_limiter = RateLimiter()


def check_rate_limit(key: str) -> bool:
    return _limiter.allow(key)


def verify_api_key(provided: Optional[str]) -> bool:
    expected = os.environ.get("API_AUTH_KEY", "").strip()
    if not expected:
        return True
    return provided == expected
