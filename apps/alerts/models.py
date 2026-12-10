
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class WeatherAlert(models.Model):

    class Metric(models.TextChoices):
        TEMPERATURE = "temperature", "Temperature"
        HUMIDITY = "humidity", "Humidity"
        WIND_SPEED = "wind_speed", "Wind Speed"
        RAIN_PROBABILITY = "rain_probability", "Rain Probability"

    class Operator(models.TextChoices):
        GT = "gt", "Greater Than"
        LT = "lt", "Less Than"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="weather_alerts"
    )

    location = models.ForeignKey(
        "locations.Location",
        on_delete=models.CASCADE,
        related_name="weather_alerts"
    )

    name = models.CharField(max_length=150)

    metric = models.CharField(
        max_length=30,
        choices=Metric.choices
    )

    operator = models.CharField(
        max_length=5,
        choices=Operator.choices
    )

    threshold = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "alerts_weather_alert"
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["user", "is_active"],
                name="alerts_user_active_idx"
            ),
            models.Index(
                fields=["location", "is_active"],
                name="alerts_loc_active_idx"
            ),
        ]

    def __str__(self):
        return f"{self.name} - {self.get_metric_display()}"


class AlertEvent(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    alert = models.ForeignKey(
        WeatherAlert,
        on_delete=models.CASCADE,
        related_name="events"
    )

    # Snapshot of the rule when it triggered.
    metric = models.CharField(
        max_length=30,
        choices=WeatherAlert.Metric.choices
    )

    operator = models.CharField(
        max_length=5,
        choices=WeatherAlert.Operator.choices
    )

    threshold_value = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    observed_value = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    # Timestamp of the weather observation that triggered the alert.
    observed_at = models.DateTimeField()

    # Timestamp when our system recorded the event.
    triggered_at = models.DateTimeField(auto_now_add=True)

    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "alerts_alert_event"
        ordering = ["-triggered_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["alert", "observed_at"],
                name="unique_alert_observation_event"
            )
        ]

        indexes = [
            models.Index(
                fields=["alert", "is_read"],
                name="alerts_event_alert_read_idx"
            ),
            models.Index(
                fields=["-triggered_at"],
                name="alerts_event_triggered_idx"
            ),
        ]

    def __str__(self):
        return f"{self.alert.name} - {self.observed_value}"
