import threading
import time
from collections import deque

from fastapi import Request

from app.errors import ApiError

hits = {}
lock = threading.Lock()


def reset():
    with lock:
        hits.clear()


def limit(name, count, secs):
    def check(request: Request):
        ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        with lock:
            q = hits.setdefault((name, ip), deque())
            while q and now - q[0] > secs:
                q.popleft()
            if len(q) >= count:
                raise ApiError(429)
            q.append(now)
            if len(hits) > 10000:
                for k in [k for k, v in hits.items() if not v or now - v[-1] > 3600]:
                    del hits[k]

    return check
