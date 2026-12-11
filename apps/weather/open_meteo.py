
import logging
import requests

from datetime import datetime, time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.db import transaction
from django.utils import timezone
from django.core.cache import cache

from apps.weather.models import (
    WeatherData,
    WeatherForecast,
    WeatherHistory,
)


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

logger = logging.getLogger(__name__)


class WeatherProviderError(Exception):
    """Raised when Open-Meteo returns invalid or unavailable data."""
    pass


def get_provider_timezone(data):
    """
    Get the timezone returned by Open-Meteo.

    Example: Asia/Kolkata, Europe/London, America/New_York.
    """
    timezone_name = data.get("timezone") or "UTC"

    try:
        return ZoneInfo(timezone_name)

    except (ZoneInfoNotFoundError, ValueError, TypeError) as exc:
        raise WeatherProviderError(
            f"Invalid provider timezone: {timezone_name}"
        ) from exc


def parse_provider_datetime(value, location_timezone):
    """
    Parse provider timestamps.

    Open-Meteo may return timestamps without UTC offsets.
    If naive, attach the provider's timezone.
    If already timezone-aware, preserve its timezone.
    """
    try:
        parsed = datetime.fromisoformat(value)

        if timezone.is_naive(parsed):
            parsed = parsed.replace(tzinfo=location_timezone)

        return parsed

    except (ValueError, TypeError) as exc:
        raise WeatherProviderError(
            f"Invalid provider timestamp: {value}"
        ) from exc


def validate_forecast_arrays(forecast_data, fields, expected_length, label):
    """
    Ensure all requested forecast arrays have matching lengths.
    This prevents IndexError when saving forecast records.
    """
    for field in fields:
        values = forecast_data.get(field)

        if not isinstance(values, list) or len(values) != expected_length:
            raise WeatherProviderError(
                f"Invalid {label} forecast data: "
                f"'{field}' expected {expected_length} values."
            )


def fetch_weather(latitude, longitude):

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "pressure_msl,"
            "cloud_cover,"
            "wind_speed_10m,"
            "wind_direction_10m"
        ),
        "hourly": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation_probability,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m,"
            "wind_direction_10m"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "precipitation_probability_max,"
            "wind_speed_10m_max,"
            "wind_direction_10m_dominant"
        ),
        "forecast_hours": 48,
        "forecast_days": 7,
        "timezone": "auto",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }

    try:
        response = requests.get(
            OPEN_METEO_URL,
            params=params,
            timeout=15,
        )

        response.raise_for_status()

        data = response.json()

        if data.get("error"):
            raise WeatherProviderError(
                data.get("reason", "Open-Meteo returned an error.")
            )

        return data

    except requests.RequestException as exc:
        raise WeatherProviderError(
            f"Unable to connect to Open-Meteo: {exc}"
        ) from exc


@transaction.atomic
def save_weather(location, data):

    current = data.get("current")

    if not current:
        raise WeatherProviderError(
            "Current weather data is missing."
        )

    # 1. Get the timezone returned by Open-Meteo.
    location_timezone = get_provider_timezone(data)

    # 2. Parse the current observation timestamp.
    # IMPORTANT: Define current_time before using it below.
    current_time = parse_provider_datetime(
        current["time"],
        location_timezone,
    )

    # 3. Get units returned by Open-Meteo.
    current_units = data.get("current_units", {})

    is_day = (
        bool(current["is_day"])
        if current.get("is_day") is not None
        else None
    )

    # Shared weather values used by current weather and history.
    shared_defaults = {
        "temperature": current.get("temperature_2m"),
        "feels_like": current.get("apparent_temperature"),
        "humidity": current.get("relative_humidity_2m"),
        "wind_speed": current.get("wind_speed_10m"),
        "wind_direction": current.get("wind_direction_10m"),
        "precipitation": current.get("precipitation"),
        "pressure": current.get("pressure_msl"),
        "cloud_cover": current.get("cloud_cover"),
        "weather_code": current.get("weather_code"),
        "is_day": is_day,
        "temperature_unit": current_units.get(
            "temperature_2m", "°C"
        ),
        "wind_speed_unit": current_units.get(
            "wind_speed_10m", "km/h"
        ),
        "precipitation_unit": current_units.get(
            "precipitation", "mm"
        ),
    }

    # 4. Save or update the current weather snapshot.
    weather_data, _ = WeatherData.objects.update_or_create(
        location=location,
        provider=WeatherData.Provider.OPEN_METEO,
        defaults={
            "observed_at": current_time,
            **shared_defaults,
        },
    )

    # 5. Save historical weather observation.
    WeatherHistory.objects.get_or_create(
        location=location,
        provider=WeatherHistory.Provider.OPEN_METEO,
        observed_at=current_time,
        defaults=shared_defaults,
    )

    # 6. Save hourly forecasts.
    hourly = data.get("hourly", {})
    hourly_times = hourly.get("time", [])

    hourly_fields = [
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation_probability",
        "precipitation",
        "wind_speed_10m",
        "wind_direction_10m",
        "weather_code",
    ]

    validate_forecast_arrays(
        hourly,
        hourly_fields,
        len(hourly_times),
        "hourly",
    )

    for index, forecast_time in enumerate(hourly_times):

        parsed_forecast_time = parse_provider_datetime(
            forecast_time,
            location_timezone,
        )

        WeatherForecast.objects.update_or_create(
            location=location,
            provider=WeatherForecast.Provider.OPEN_METEO,
            forecast_type=WeatherForecast.ForecastType.HOURLY,
            forecast_time=parsed_forecast_time,
            defaults={
                "temperature": hourly["temperature_2m"][index],
                "humidity": hourly["relative_humidity_2m"][index],
                "precipitation": hourly["precipitation"][index],
                "precipitation_probability": (
                    hourly["precipitation_probability"][index]
                ),
                "wind_speed": hourly["wind_speed_10m"][index],
                "wind_direction": hourly["wind_direction_10m"][index],
                "weather_code": hourly["weather_code"][index],
            },
        )

    # 7. Save daily forecasts.
    daily = data.get("daily", {})
    daily_times = daily.get("time", [])

    daily_fields = [
        "temperature_2m_min",
        "temperature_2m_max",
        "precipitation_sum",
        "precipitation_probability_max",
        "wind_speed_10m_max",
        "wind_direction_10m_dominant",
        "weather_code",
    ]

    validate_forecast_arrays(
        daily,
        daily_fields,
        len(daily_times),
        "daily",
    )

    for index, forecast_date in enumerate(daily_times):

        try:
            forecast_day = datetime.combine(
                datetime.fromisoformat(forecast_date).date(),
                time.min,
                tzinfo=location_timezone,
            )

        except (ValueError, TypeError) as exc:
            raise WeatherProviderError(
                f"Invalid daily forecast date: {forecast_date}"
            ) from exc

        WeatherForecast.objects.update_or_create(
            location=location,
            provider=WeatherForecast.Provider.OPEN_METEO,
            forecast_type=WeatherForecast.ForecastType.DAILY,
            forecast_time=forecast_day,
            defaults={
                "temperature_min": daily["temperature_2m_min"][index],
                "temperature_max": daily["temperature_2m_max"][index],
                "precipitation": daily["precipitation_sum"][index],
                "precipitation_probability": (
                    daily["precipitation_probability_max"][index]
                ),
                "wind_speed": daily["wind_speed_10m_max"][index],
                "wind_direction": (
                    daily["wind_direction_10m_dominant"][index]
                ),
                "weather_code": daily["weather_code"][index],
            },
        )

    return weather_data


def refresh_location_weather(location):

    latitude = location.point.y
    longitude = location.point.x

    data = fetch_weather(latitude, longitude)

    # Step 1: Save current, historical, and forecast weather.
    weather = save_weather(location, data)

    # Step 2: Invalidate cached current weather after successful save.
    cache_key = f"weather:current:{location.id}"

    try:
        cache.delete(cache_key)

        logger.info(
            "Current weather cache invalidated for location %s",
            location.id,
        )

    except Exception:
        logger.exception(
            "Cache invalidation failed for location %s",
            location.id,
        )

    # Step 3: Evaluate alert rules after weather data is saved.
    try:
        from apps.alerts.services import evaluate_location_alerts

        created_events = evaluate_location_alerts(location)

        logger.info(
            "Alert evaluation completed for location %s. "
            "New events: %s",
            location.id,
            created_events,
        )

    except Exception:
        logger.exception(
            "Alert evaluation failed for location %s",
            location.id,
        )

    return weather
