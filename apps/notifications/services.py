
from .models import Notification


def create_weather_alert_notification(event):
    alert = event.alert

    metric_labels = {
        "temperature": "Temperature",
        "humidity": "Humidity",
        "wind_speed": "Wind speed",
        "rain_probability": "Rain probability",
    }

    units = {
        "temperature": "°C",
        "humidity": "%",
        "wind_speed": "km/h",
        "rain_probability": "%",
    }

    metric_label = metric_labels.get(event.metric, event.metric)
    unit = units.get(event.metric, "")

    operator_text = {
        "gt": "exceeded",
        "lt": "fell below",
    }.get(event.operator, "matched")

    title = f"Weather alert: {alert.name}"

    message = (
        f"{metric_label} at {alert.location.name} "
        f"{operator_text} your threshold of "
        f"{event.threshold_value}{unit}. "
        f"Observed value: {event.observed_value}{unit}."
    )

    notification, created = Notification.objects.get_or_create(
        alert_event=event,
        defaults={
            "user": alert.user,
            "notification_type": Notification.NotificationType.WEATHER_ALERT,
            "title": title,
            "message": message,
        },
    )

    return notification, created
