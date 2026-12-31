from django.conf import settings
from django.core.cache import cache

from .forward import forward_geocode
from .rate_limit import nominatim_request_slot


def forward_geocode_cached(query: str) -> list[dict]:

    normalized_query = " ".join(query.strip().lower().split())

    cache_key = f"geocoding:search:{normalized_query}"

    cached_results = cache.get(cache_key)

    if cached_results is not None:
        return cached_results

    with nominatim_request_slot():

        # Double-check cache after acquiring the lock.
        cached_results = cache.get(cache_key)

        if cached_results is not None:
            return cached_results

        results = forward_geocode(query=query)

        cache.set(
            cache_key,
            results,
            timeout=settings.GEOCODING_CACHE_TIMEOUT,
        )

        return results