import requests

from django.conf import settings
from rest_framework.exceptions import APIException


NOMINATIM_REVERSE_URL = (
    "https://nominatim.openstreetmap.org/reverse"
)


class GeocodingServiceError(APIException):
    status_code = 503
    default_detail = "Geocoding service is temporarily unavailable."
    default_code = "geocoding_service_unavailable"


def reverse_geocode(latitude: float, longitude: float) -> dict:

    headers = {
        "User-Agent": getattr(
            settings,
            "GEOCODING_USER_AGENT",
            "GeoWeather/1.0"
        )
    }

    params = {
        "lat": latitude,
        "lon": longitude,
        "format": "jsonv2",
        "addressdetails": 1,
        "zoom": 18,
    }

    try:
        response = requests.get(
            NOMINATIM_REVERSE_URL,
            params=params,
            headers=headers,
            timeout=10,
        )

        response.raise_for_status()

        result = response.json()

    except requests.RequestException as error:
        raise GeocodingServiceError() from error

    except ValueError as error:
        raise GeocodingServiceError() from error

    address_data = result.get("address", {})

    if not isinstance(address_data, dict):
        address_data = {}

    city = (
        address_data.get("city")
        or address_data.get("town")
        or address_data.get("village")
        or address_data.get("municipality")
        or ""
    )

    street_parts = [
        address_data.get("house_number"),
        address_data.get("road"),
    ]

    street = " ".join(
        part for part in street_parts if part
    )

    address = (
        street
        or address_data.get("suburb")
        or address_data.get("neighbourhood")
        or address_data.get("quarter")
        or ""
    )

    return {
        "latitude": latitude,
        "longitude": longitude,
        "found": bool(result.get("display_name")),
        "display_name": result.get("display_name", ""),
        "address": address,
        "city": city,
        "state": address_data.get("state", ""),
        "country": address_data.get("country", ""),
    }