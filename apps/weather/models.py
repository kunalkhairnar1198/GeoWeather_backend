from django.db import models
from apps.locations.models import Location


class WeatherData(models.Model):

    class Provider(models.TextChoices):
        OPEN_METEO = "open_meteo", "Open-Meteo"
        NWS = "nws", "National Weather Service"

    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name="weather_data"
    )

    provider = models.CharField(
        max_length=30,
        choices=Provider.choices,
        default=Provider.OPEN_METEO
    )

    observed_at = models.DateTimeField()
    fetched_at = models.DateTimeField(auto_now=True)

    temperature = models.FloatField(null=True, blank=True)
    feels_like = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)

    wind_speed = models.FloatField(null=True, blank=True)
    wind_direction = models.FloatField(null=True, blank=True)

    precipitation = models.FloatField(null=True, blank=True)
    pressure = models.FloatField(null=True, blank=True)
    cloud_cover = models.FloatField(null=True, blank=True)

    weather_code = models.IntegerField(null=True, blank=True)
    is_day = models.BooleanField(null=True, blank=True)

    temperature_unit = models.CharField(
        max_length=20,
        default="°C"
    )

    wind_speed_unit = models.CharField(
        max_length=20,
        default="km/h"
    )

    precipitation_unit = models.CharField(
        max_length=20,
        default="mm"
    )

    class Meta:
        db_table = "weather_data"
        constraints = [
            models.UniqueConstraint(
                fields=["location", "provider"],
                name="unique_current_weather_provider"
            )
        ]
        indexes = [
            models.Index(fields=["location", "observed_at"]),
        ]

    def __str__(self):
        return f"{self.location.name} - {self.temperature}°C"


class WeatherForecast(models.Model):

    class Provider(models.TextChoices):
        OPEN_METEO = "open_meteo", "Open-Meteo"
        NWS = "nws", "National Weather Service"

    class ForecastType(models.TextChoices):
        HOURLY = "hourly", "Hourly"
        DAILY = "daily", "Daily"

    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name="forecasts"
    )

    provider = models.CharField(
        max_length=30,
        choices=Provider.choices,
        default=Provider.OPEN_METEO
    )

    forecast_type = models.CharField(
        max_length=20,
        choices=ForecastType.choices
    )

    forecast_time = models.DateTimeField()

    fetched_at = models.DateTimeField(auto_now=True)

    temperature = models.FloatField(null=True, blank=True)
    temperature_min = models.FloatField(null=True, blank=True)
    temperature_max = models.FloatField(null=True, blank=True)

    feels_like = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)

    precipitation = models.FloatField(null=True, blank=True)
    precipitation_probability = models.FloatField(
        null=True,
        blank=True
    )

    wind_speed = models.FloatField(null=True, blank=True)
    wind_direction = models.FloatField(null=True, blank=True)

    weather_code = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = "weather_forecasts"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "location",
                    "provider",
                    "forecast_type",
                    "forecast_time",
                ],
                name="unique_location_weather_forecast"
            )
        ]

        indexes = [
            models.Index(
                fields=["location", "forecast_type", "forecast_time"]
            )
        ]

        ordering = ["forecast_time"]

    def __str__(self):
        return (
            f"{self.location.name} - "
            f"{self.forecast_type} - {self.forecast_time}"
        )

class WeatherHistory(models.Model):

    class Provider(models.TextChoices):
        OPEN_METEO = "open_meteo", "Open-Meteo"
        NWS = "nws", "National Weather Service"

    location = models.ForeignKey(
        "locations.Location",
        on_delete=models.CASCADE,
        related_name="weather_history"
    )

    provider = models.CharField(
        max_length=30,
        choices=Provider.choices,
        default=Provider.OPEN_METEO
    )

    observed_at = models.DateTimeField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    temperature = models.FloatField(null=True, blank=True)
    feels_like = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)

    wind_speed = models.FloatField(null=True, blank=True)
    wind_direction = models.FloatField(null=True, blank=True)

    precipitation = models.FloatField(null=True, blank=True)
    pressure = models.FloatField(null=True, blank=True)
    cloud_cover = models.FloatField(null=True, blank=True)

    weather_code = models.IntegerField(null=True, blank=True)
    is_day = models.BooleanField(null=True, blank=True)

    temperature_unit = models.CharField(
        max_length=20,
        default="°C"
    )

    wind_speed_unit = models.CharField(
        max_length=20,
        default="km/h"
    )

    precipitation_unit = models.CharField(
        max_length=20,
        default="mm"
    )

    class Meta:
        db_table = "weather_history"

        constraints = [
            models.UniqueConstraint(
                fields=["location", "provider", "observed_at"],
                name="unique_weather_history_observation"
            )
        ]

        indexes = [
            models.Index(
                fields=["location", "observed_at"],
                name="weather_hist_loc_time_idx"
            ),
            models.Index(
                fields=["provider", "observed_at"],
                name="weather_hist_provider_time_idx"
            )
        ]

        ordering = ["-observed_at"]

    def __str__(self):
        return (
            f"{self.location.name} - "
            f"{self.temperature}°C - "
            f"{self.observed_at}"
        )