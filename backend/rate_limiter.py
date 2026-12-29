
import time
import threading

from collections import defaultdict, deque
from datetime import datetime, timezone

from fastapi import Request, HTTPException


REQUESTS_PER_MINUTE = 5
DAILY_REQUEST_LIMIT = 50
MAX_CONCURRENT_REQUESTS = 2

request_history = defaultdict(deque)

lock = threading.Lock()

ai_semaphore = threading.BoundedSemaphore(
    MAX_CONCURRENT_REQUESTS
)

daily_usage = {
    "date": datetime.now(timezone.utc).date(),
    "count": 0
}


def check_rate_limit(request: Request):

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    now = time.monotonic()
    today = datetime.now(timezone.utc).date()

    with lock:

        if daily_usage["date"] != today:

            daily_usage["date"] = today
            daily_usage["count"] = 0

        # Remove expired request records
        for ip in list(request_history):

            history = request_history[ip]

            while history and now - history[0] >= 60:
                history.popleft()

            if not history:
                del request_history[ip]

        history = request_history[client_ip]

        if len(history) >= REQUESTS_PER_MINUTE:

            retry_after = max(
                1,
                int(60 - (now - history[0])) + 1
            )

            raise HTTPException(
                status_code=429,
                detail=(
                    "Too many requests. "
                    "Please wait before trying again."
                ),
                headers={
                    "Retry-After": str(retry_after)
                }
            )

        if daily_usage["count"] >= DAILY_REQUEST_LIMIT:

            raise HTTPException(
                status_code=429,
                detail=(
                    "Daily AI demo limit reached. "
                    "Please try again tomorrow."
                )
            )

        if not ai_semaphore.acquire(blocking=False):

            raise HTTPException(
                status_code=429,
                detail=(
                    "The AI assistant is currently busy. "
                    "Please try again shortly."
                ),
                headers={"Retry-After": "5"}
            )

        history.append(now)
        daily_usage["count"] += 1

    try:

        yield

    finally:

        ai_semaphore.release()
