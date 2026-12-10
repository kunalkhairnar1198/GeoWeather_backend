from django.db.models import Avg, Min, Max, Count, F
from django.db.models.functions import TruncDate

from apps.locations.models import Location
from apps.weather.models import WeatherHistory


def build_daily_weather_analytics(
    user,
    start_date,
    end_date,
    location_id=None
):
    # 1. Get active locations belonging to this user.
    locations = Location.objects.filter(
        user=user,
        is_active=True
    )

    # 2. Get historical weather for those locations.
    history_queryset = WeatherHistory.objects.filter(
        location__in=locations,
        provider=WeatherHistory.Provider.OPEN_METEO,
        observed_at__date__range=(start_date, end_date)
    )

    # 3. Apply an optional location filter.
    if location_id:
        history_queryset = history_queryset.filter(
            location_id=location_id
        )

    # 4. Calculate overall statistics.
    overall_statistics = history_queryset.aggregate(
        average_temperature=Avg("temperature"),
        minimum_temperature=Min("temperature"),
        maximum_temperature=Max("temperature"),
        average_humidity=Avg("humidity"),
        average_wind_speed=Avg("wind_speed"),
        total_observations=Count("id"),
    )

    # 5. Group historical observations by day and location.
    daily_data = (
        history_queryset
        .annotate(
            day=TruncDate("observed_at")
        )
        .values(
            "day",
            "location_id",
            location_name=F("location__name"),
            city=F("location__city"),
        )
        .annotate(
            average_temperature=Avg("temperature"),
            minimum_temperature=Min("temperature"),
            maximum_temperature=Max("temperature"),
            average_humidity=Avg("humidity"),
            average_wind_speed=Avg("wind_speed"),
            observation_count=Count("id"),
        )
        .order_by("day", "location__name")
    )

    # 6. Return calculated information.
    return {
        "filters": {
            "start_date": start_date,
            "end_date": end_date,
            "location_id": location_id,
        },

        "overall_statistics": overall_statistics,

        "daily_data": daily_data,
    }