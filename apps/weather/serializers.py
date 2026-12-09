from rest_framework import serializers

from .models import WeatherData, WeatherForecast


class WeatherDataSerializer(serializers.ModelSerializer):

    location_name = serializers.CharField(
        source="location.name",
        read_only=True
    )

    class Meta:
        model = WeatherData
        fields = [
            "id",
            "location",
            "location_name",
            "provider",
            "observed_at",
            "fetched_at",
            "temperature",
            "feels_like",
            "humidity",
            "wind_speed",
            "wind_direction",
            "precipitation",
            "pressure",
            "cloud_cover",
            "weather_code",
            "is_day",
            "temperature_unit",
            "wind_speed_unit",
            "precipitation_unit",
        ]


class WeatherForecastSerializer(serializers.ModelSerializer):

    location_name = serializers.CharField(
        source="location.name",
        read_only=True
    )

    class Meta:
        model = WeatherForecast
        fields = [
            "id",
            "location",
            "location_name",
            "provider",
            "forecast_type",
            "forecast_time",
            "fetched_at",
            "temperature",
            "temperature_min",
            "temperature_max",
            "feels_like",
            "humidity",
            "precipitation",
            "precipitation_probability",
            "wind_speed",
            "wind_direction",
            "weather_code",
        ]