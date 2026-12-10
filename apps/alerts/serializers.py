
from rest_framework import serializers

from apps.locations.models import Location
from .models import WeatherAlert, AlertEvent


class WeatherAlertSerializer(serializers.ModelSerializer):

    location_name = serializers.CharField(
        source="location.name",
        read_only=True
    )

    class Meta:
        model = WeatherAlert
        fields = [
            "id",
            "location",
            "location_name",
            "name",
            "metric",
            "operator",
            "threshold",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "location_name",
            "created_at",
            "updated_at",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get("request")

        if request and request.user.is_authenticated:
            self.fields["location"].queryset = Location.objects.filter(
                user=request.user,
                is_active=True
            )

    def validate(self, attrs):
        metric = attrs.get(
            "metric",
            getattr(self.instance, "metric", None)
        )
        threshold = attrs.get(
            "threshold",
            getattr(self.instance, "threshold", None)
        )

        if metric in [
            WeatherAlert.Metric.HUMIDITY,
            WeatherAlert.Metric.RAIN_PROBABILITY,
        ]:
            if threshold is not None and not 0 <= threshold <= 100:
                raise serializers.ValidationError({
                    "threshold": "This metric must be between 0 and 100."
                })

        if (
            metric == WeatherAlert.Metric.WIND_SPEED
            and threshold is not None
            and threshold < 0
        ):
            raise serializers.ValidationError({
                "threshold": "Wind speed cannot be negative."
            })

        return attrs

    def create(self, validated_data):
        return WeatherAlert.objects.create(
            user=self.context["request"].user,
            **validated_data
        )


class AlertEventSerializer(serializers.ModelSerializer):

    alert_name = serializers.CharField(
        source="alert.name",
        read_only=True
    )

    location_name = serializers.CharField(
        source="alert.location.name",
        read_only=True
    )

    metric_label = serializers.CharField(
        source="get_metric_display",
        read_only=True
    )

    class Meta:
        model = AlertEvent
        fields = [
            "id",
            "alert",
            "alert_name",
            "location_name",
            "metric",
            "metric_label",
            "operator",
            "threshold_value",
            "observed_value",
            "observed_at",
            "triggered_at",
            "is_read",
            "read_at",
        ]
        read_only_fields = fields
