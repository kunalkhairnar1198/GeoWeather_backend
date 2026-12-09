from rest_framework import serializers


class DashboardStatisticsSerializer(serializers.Serializer):
    total_locations = serializers.IntegerField()
    total_favorites = serializers.IntegerField()
    locations_with_weather = serializers.IntegerField()


class DashboardWeatherSerializer(serializers.Serializer):
    location_id = serializers.UUIDField(source="location.id")
    location_name = serializers.CharField(source="location.name")
    city = serializers.CharField(source="location.city", allow_null=True)
    country = serializers.CharField(
        source="location.country",
        allow_null=True
    )

    temperature = serializers.FloatField(allow_null=True)
    feels_like = serializers.FloatField(allow_null=True)
    humidity = serializers.FloatField(allow_null=True)

    wind_speed = serializers.FloatField(allow_null=True)
    wind_direction = serializers.FloatField(allow_null=True)

    precipitation = serializers.FloatField(allow_null=True)
    pressure = serializers.FloatField(allow_null=True)
    cloud_cover = serializers.FloatField(allow_null=True)

    weather_code = serializers.IntegerField(allow_null=True)
    is_day = serializers.BooleanField(allow_null=True)

    observed_at = serializers.DateTimeField()
    fetched_at = serializers.DateTimeField()


class DashboardLocationSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    city = serializers.CharField(allow_null=True)
    country = serializers.CharField(allow_null=True)
    category = serializers.CharField()
    created_at = serializers.DateTimeField()


class DashboardSummarySerializer(serializers.Serializer):
    statistics = DashboardStatisticsSerializer()

    weather_overview = DashboardWeatherSerializer(many=True)

    recent_locations = DashboardLocationSerializer(many=True)

    recent_weather_updates = DashboardWeatherSerializer(many=True)