"""Simple in-memory limiter. For several server processes, move this to Redis."""
import threading, time
from collections import defaultdict, deque
from fastapi import HTTPException

_hits = defaultdict(deque)
_lock = threading.Lock()

def hit(key: str, limit: int, window: int, msg: str = "Too many attempts. Please try again later."):
    t = time.monotonic()
    with _lock:
        q = _hits[key]
        while q and t - q[0] > window:
            q.popleft()
        if len(q) >= limit:
            raise HTTPException(429, msg)
        q.append(t)
