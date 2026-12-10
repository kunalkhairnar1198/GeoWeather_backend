
from decimal import Decimal
from django.utils import timezone
from apps.weather.models import WeatherData, WeatherForecast
from .models import WeatherAlert, AlertEvent


def get_alert_observation(alert):
    """
    Return the latest relevant value and its observation timestamp.
    """

    if alert.metric == WeatherAlert.Metric.RAIN_PROBABILITY:

        forecast = WeatherForecast.objects.filter(
            location=alert.location,
            provider=WeatherForecast.Provider.OPEN_METEO,
            forecast_type=WeatherForecast.ForecastType.HOURLY,
            forecast_time__gte=timezone.now(),
        ).order_by("forecast_time").first()

        if not forecast:
            return None, None

        value = forecast.precipitation_probability

        return value, forecast.forecast_time

    weather = WeatherData.objects.filter(
        location=alert.location,
        provider=WeatherData.Provider.OPEN_METEO,
    ).first()

    if not weather:
        return None, None

    metric_fields = {
        WeatherAlert.Metric.TEMPERATURE: "temperature",
        WeatherAlert.Metric.HUMIDITY: "humidity",
        WeatherAlert.Metric.WIND_SPEED: "wind_speed",
    }

    field_name = metric_fields.get(alert.metric)

    if not field_name:
        return None, None

    return getattr(weather, field_name), weather.observed_at


def is_alert_triggered(alert, observed_value):
    """
    Compare the observed value with the configured threshold.
    """

    if observed_value is None:
        return False

    observed_value = Decimal(str(observed_value))
    threshold = alert.threshold

    if alert.operator == WeatherAlert.Operator.GT:
        return observed_value > threshold

    if alert.operator == WeatherAlert.Operator.LT:
        return observed_value < threshold

    return False


def evaluate_location_alerts(location):
    """
    Evaluate every active alert for a location.

    Returns the number of newly created events.
    """

    alerts = WeatherAlert.objects.filter(
        location=location,
        is_active=True,
        user=location.user,
    )

    created_events = 0

    for alert in alerts:
        observed_value, observed_at = get_alert_observation(alert)

        if observed_value is None or observed_at is None:
            continue

        if not is_alert_triggered(alert, observed_value):
            continue

        event, created = AlertEvent.objects.get_or_create(
            alert=alert,
            observed_at=observed_at,
            defaults={
                "metric": alert.metric,
                "operator": alert.operator,
                "threshold_value": alert.threshold,
                "observed_value": Decimal(str(observed_value)),
            },
            
        )

        
        if created:
            from apps.notifications.services import (
                create_weather_alert_notification
            )

            create_weather_alert_notification(event)
            created_events += 1


    return created_events
