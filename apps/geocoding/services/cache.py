from django.conf import settings
from django.core.cache import cache

from .nominatim import reverse_geocode
from .rate_limit import nominatim_request_slot


def _build_cache_key(latitude: float, longitude: float) -> str:
    # 5 decimal places ~= 1 metre; nearby clicks share one cache entry.
    return (
        f"geocoding:reverse:"
        f"{round(latitude, 5):.5f}:"
        f"{round(longitude, 5):.5f}"
    )


def _from_cache(cache_key: str, latitude: float, longitude: float):
    cached_data = cache.get(cache_key)

    if cached_data is None:
        return None

    # Return the coordinates supplied in the current request.
    cached_data = cached_data.copy()
    cached_data["latitude"] = latitude
    cached_data["longitude"] = longitude
    return cached_data


def reverse_geocode_cached(
    latitude: float,
    longitude: float,
) -> dict:

    cache_key = _build_cache_key(latitude, longitude)

    # First cache check: cache hits never touch the provider limiter.
    cached_data = _from_cache(cache_key, latitude, longitude)
    if cached_data is not None:
        return cached_data

    # Acquire the global Nominatim request slot.
    with nominatim_request_slot():

        # Check again: another request may have populated this cache
        # entry while we were waiting for the lock.
        cached_data = _from_cache(cache_key, latitude, longitude)
        if cached_data is not None:
            return cached_data

        # Only an uncached request reaches Nominatim.
        result = reverse_geocode(
            latitude=latitude,
            longitude=longitude,
        )

        cache.set(
            cache_key,
            result,
            timeout=settings.GEOCODING_CACHE_TIMEOUT,
        )

        return result
