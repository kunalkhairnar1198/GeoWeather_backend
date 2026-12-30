import time
import uuid
from contextlib import contextmanager

from django_redis import get_redis_connection
from rest_framework.exceptions import APIException


# Raw Redis keys (get_redis_connection bypasses Django's KEY_PREFIX,
# so the "geoweather:" prefix is written explicitly here).
LOCK_KEY = "geoweather:geocoding:nominatim:lock"
LAST_REQUEST_KEY = "geoweather:geocoding:nominatim:last_request"

# Nominatim usage policy: at most 1 request per second.
REQUEST_INTERVAL = 1.0

# Must stay longer than the provider timeout (10s) plus pacing sleep.
LOCK_TIMEOUT = 30

# How long a request waits for its turn before giving up.
LOCK_WAIT_TIMEOUT = 20


class GeocodingRateLimitError(APIException):
    status_code = 503
    default_detail = (
        "Geocoding service is busy. Please try again shortly."
    )
    default_code = "geocoding_rate_limit_unavailable"


# Delete the lock only if this request still owns it.
RELEASE_LOCK_SCRIPT = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""


@contextmanager
def nominatim_request_slot():
    """
    Provides a globally shared request slot for Nominatim.

    All Django workers and authenticated users share this limiter.
    """

    try:
        redis_client = get_redis_connection("default")
    except Exception as error:
        raise GeocodingRateLimitError() from error

    lock_token = str(uuid.uuid4())
    deadline = time.monotonic() + LOCK_WAIT_TIMEOUT
    lock_acquired = False

    try:
        # Acquire a distributed Redis lock.
        while time.monotonic() < deadline:
            try:
                lock_acquired = redis_client.set(
                    LOCK_KEY,
                    lock_token,
                    nx=True,
                    ex=LOCK_TIMEOUT,
                )
            except Exception as error:
                raise GeocodingRateLimitError() from error

            if lock_acquired:
                break

            time.sleep(0.1)

        if not lock_acquired:
            raise GeocodingRateLimitError()

        # Wait until at least REQUEST_INTERVAL has passed since the
        # previous Nominatim request.
        try:
            last_request = redis_client.get(LAST_REQUEST_KEY)

            if last_request is not None:
                elapsed = time.time() - float(last_request)
                remaining = REQUEST_INTERVAL - elapsed

                if remaining > 0:
                    time.sleep(remaining)

            # Record the time immediately before the provider request.
            redis_client.set(
                LAST_REQUEST_KEY,
                str(time.time()),
                ex=60,
            )

        except Exception as error:
            raise GeocodingRateLimitError() from error

        yield

    finally:
        if lock_acquired:
            try:
                redis_client.eval(
                    RELEASE_LOCK_SCRIPT,
                    1,
                    LOCK_KEY,
                    lock_token,
                )
            except Exception:
                # The lock also has an expiry as a safety mechanism.
                pass
