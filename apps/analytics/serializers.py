from datetime import timedelta

from rest_framework import serializers


class AnalyticsQuerySerializer(serializers.Serializer):

    start_date = serializers.DateField(required=True)

    end_date = serializers.DateField(required=True)

    location_id = serializers.UUIDField(
        required=False,
        allow_null=True
    )

    def validate(self, attrs):

        start_date = attrs["start_date"]
        end_date = attrs["end_date"]

        if end_date < start_date:
            raise serializers.ValidationError({
                "end_date": "End date cannot be earlier than start date."
            })

        if end_date - start_date > timedelta(days=365):
            raise serializers.ValidationError({
                "date_range": "Maximum supported date range is 365 days."
            })

        return attrs


class OverallWeatherStatisticsSerializer(serializers.Serializer):

    average_temperature = serializers.FloatField(allow_null=True)
    minimum_temperature = serializers.FloatField(allow_null=True)
    maximum_temperature = serializers.FloatField(allow_null=True)

    average_humidity = serializers.FloatField(allow_null=True)
    average_wind_speed = serializers.FloatField(allow_null=True)

    total_observations = serializers.IntegerField()


class DailyWeatherAnalyticsSerializer(serializers.Serializer):

    day = serializers.DateField()

    location_id = serializers.UUIDField()
    location_name = serializers.CharField()
    city = serializers.CharField(allow_null=True)

    average_temperature = serializers.FloatField(allow_null=True)
    minimum_temperature = serializers.FloatField(allow_null=True)
    maximum_temperature = serializers.FloatField(allow_null=True)

    average_humidity = serializers.FloatField(allow_null=True)
    average_wind_speed = serializers.FloatField(allow_null=True)

    observation_count = serializers.IntegerField()

    

class WeatherAnalyticsResponseSerializer(serializers.Serializer):

    filters = serializers.DictField()

    overall_statistics = OverallWeatherStatisticsSerializer()

    daily_data = DailyWeatherAnalyticsSerializer(many=True)