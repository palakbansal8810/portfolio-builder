import time
from collections import defaultdict, deque

from fastapi import Request

from .errors import HttpError


def rate_limit(limit: int, window_s: int = 60):
    """Tiny in-memory sliding-window limiter, per client IP. Swap for Redis if you run several workers."""
    hits: dict[str, deque[float]] = defaultdict(deque)

    async def dependency(request: Request) -> None:
        key = request.client.host if request.client else "anon"
        now = time.monotonic()
        q = hits[key]
        while q and now - q[0] > window_s:
            q.popleft()
        if len(q) >= limit:
            raise HttpError(429, "Too many requests. Please slow down.")
        q.append(now)

    return dependency
