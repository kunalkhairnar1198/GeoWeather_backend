from django.urls import path

from .views import (
    CurrentWeatherAPIView,
    RefreshWeatherAPIView,
    WeatherForecastAPIView,
)

urlpatterns = [
    path(
        "locations/<uuid:location_id>/current/",
        CurrentWeatherAPIView.as_view(),
        name="current-weather"
    ),

    path(
        "locations/<uuid:location_id>/refresh/",
        RefreshWeatherAPIView.as_view(),
        name="refresh-weather"
    ),

    path(
        "locations/<uuid:location_id>/forecast/",
        WeatherForecastAPIView.as_view(),
        name="weather-forecast"
    ),
]