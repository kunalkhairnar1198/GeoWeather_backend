
from django.contrib import admin

from .models import WeatherAlert, AlertEvent


@admin.register(WeatherAlert)
class WeatherAlertAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "user",
        "location",
        "metric",
        "operator",
        "threshold",
        "is_active",
        "created_at",
    )

    list_filter = (
        "metric",
        "operator",
        "is_active",
    )

    search_fields = (
        "name",
        "user__email",
        "location__name",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )


@admin.register(AlertEvent)
class AlertEventAdmin(admin.ModelAdmin):
    list_display = (
        "alert",
        "metric",
        "threshold_value",
        "observed_value",
        "observed_at",
        "is_read",
        "triggered_at",
    )

    list_filter = (
        "metric",
        "is_read",
    )

    search_fields = (
        "alert__name",
        "alert__user__email",
        "alert__location__name",
    )

    readonly_fields = (
        "id",
        "triggered_at",
    )
