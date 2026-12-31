import requests

from django.conf import settings
from rest_framework.exceptions import APIException

NOMINATIM_SEARCH_URL = "https://nominatim.openstreetmap.org/search"


class ForwardGeocodingServiceError(APIException):
    status_code = 503
    default_detail = "Location search service is temporarily unavailable."
    default_code = "forward_geocoding_unavailable"


def forward_geocode(query: str) -> list[dict]:

    headers = {
        "User-Agent": settings.GEOCODING_USER_AGENT
    }

    params = {
        "q": query,
        "format": "jsonv2",
        "addressdetails": 1,
        "limit": 5,
    }

    try:
        response = requests.get(
            NOMINATIM_SEARCH_URL,
            params=params,
            headers=headers,
            timeout=10,
        )

        response.raise_for_status()
        results = response.json()

    except (requests.RequestException, ValueError) as error:
        raise ForwardGeocodingServiceError() from error

    normalized_results = []

    for item in results:

        address_data = item.get("address", {})

        normalized_results.append({
            "latitude": float(item["lat"]),
            "longitude": float(item["lon"]),
            "display_name": item.get("display_name", ""),
            "address": (
                address_data.get("road")
                or address_data.get("neighbourhood")
                or address_data.get("suburb")
                or ""
            ),
            "city": (
                address_data.get("city")
                or address_data.get("town")
                or address_data.get("village")
                or address_data.get("municipality")
                or ""
            ),
            "state": address_data.get("state", ""),
            "country": address_data.get("country", ""),
            "postcode": address_data.get("postcode", ""),
        })

    return normalized_results