from apps.locations.models import Location, FavoriteLocation
from apps.weather.models import WeatherData


def build_dashboard_summary(user):

    # 1. Get active locations belonging to the logged-in user.
    locations = Location.objects.filter(
        user=user,
        is_active=True
    )

    # 2. Count total active locations.
    total_locations = locations.count()

    # 3. Count user's favorite locations.
    total_favorites = FavoriteLocation.objects.filter(
        user=user,
        location__user=user,
        location__is_active=True
    ).count()

    # 4. Get current weather for the user's active locations.
    weather_queryset = WeatherData.objects.filter(
        location__in=locations,
        provider=WeatherData.Provider.OPEN_METEO
    ).select_related("location")

    # 5. Count locations with available weather data.
    locations_with_weather = weather_queryset.count()

    # 6. Get recent locations.
    recent_locations = locations.order_by(
        "-created_at"
    )[:5]

    # 7. Get all available current weather snapshots.
    weather_overview = weather_queryset.order_by(
        "location__name"
    )

    # 8. Get the five most recently fetched weather records.
    recent_weather_updates = weather_queryset.order_by(
        "-fetched_at"
    )[:5]

    return {
        "statistics": {
            "total_locations": total_locations,
            "total_favorites": total_favorites,
            "locations_with_weather": locations_with_weather,
        },

        "weather_overview": weather_overview,

        "recent_locations": recent_locations,

        "recent_weather_updates": recent_weather_updates,
    }