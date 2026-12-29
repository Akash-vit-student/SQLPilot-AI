
import sys
import pytest

from pathlib import Path
from fastapi import Request, HTTPException

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "backend")
)

import rate_limiter as rl


@pytest.fixture(autouse=True)
def reset_limits():

    rl.request_history.clear()
    rl.daily_usage["count"] = 0

    yield

    rl.request_history.clear()
    rl.daily_usage["count"] = 0


def make_request(ip="127.0.0.1"):

    return Request({
        "type": "http",
        "client": (ip, 12345)
    })


def send_request(ip="127.0.0.1"):

    limiter = rl.check_rate_limit(
        make_request(ip)
    )

    try:
        next(limiter)
    finally:
        limiter.close()


def test_normal_request():

    send_request()

    assert rl.daily_usage["count"] == 1


def test_five_requests_allowed():

    for _ in range(5):
        send_request()

    assert rl.daily_usage["count"] == 5


def test_sixth_request_blocked():

    for _ in range(5):
        send_request()

    with pytest.raises(HTTPException) as error:
        send_request()

    assert error.value.status_code == 429


def test_different_ip_allowed():

    for _ in range(5):
        send_request("127.0.0.1")

    send_request("127.0.0.2")

    assert rl.daily_usage["count"] == 6


def test_daily_limit():

    rl.daily_usage["count"] = rl.DAILY_REQUEST_LIMIT

    with pytest.raises(HTTPException) as error:
        send_request()

    assert error.value.status_code == 429


def test_concurrent_request_limit():

    first = rl.check_rate_limit(
        make_request("127.0.0.1")
    )

    second = rl.check_rate_limit(
        make_request("127.0.0.2")
    )

    third = rl.check_rate_limit(
        make_request("127.0.0.3")
    )

    try:

        next(first)
        next(second)

        with pytest.raises(HTTPException) as error:
            next(third)

        assert error.value.status_code == 429

    finally:

        first.close()
        second.close()
        third.close()


def test_concurrency_slot_released():

    send_request()
    send_request()
    send_request()

    assert rl.daily_usage["count"] == 3
