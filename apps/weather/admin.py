from django.contrib import admin

from .models import WeatherData, WeatherForecast

from .models import WeatherHistory


@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):

    list_display = (
        "location",
        "provider",
        "temperature",
        "humidity",
        "wind_speed",
        "observed_at",
        "fetched_at",
    )

    list_filter = ("provider", "observed_at")
    search_fields = ("location__name", "location__user__email")

    readonly_fields = ("fetched_at",)


@admin.register(WeatherForecast)
class WeatherForecastAdmin(admin.ModelAdmin):

    list_display = (
        "location",
        "provider",
        "forecast_type",
        "forecast_time",
        "temperature",
        "temperature_min",
        "temperature_max",
    )

    list_filter = ("provider", "forecast_type")
    search_fields = ("location__name",)

@admin.register(WeatherHistory)
class WeatherHistoryAdmin(admin.ModelAdmin):

    list_display = (
        "location",
        "provider",
        "temperature",
        "humidity",
        "wind_speed",
        "observed_at",
        "recorded_at",
    )

    list_filter = (
        "provider",
        "observed_at",
    )

    search_fields = (
        "location__name",
        "location__city",
    )

    readonly_fields = (
        "recorded_at",
    )

    ordering = ("-observed_at",)