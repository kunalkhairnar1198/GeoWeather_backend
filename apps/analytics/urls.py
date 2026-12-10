from django.urls import path

from .views import DailyWeatherAnalyticsAPIView


urlpatterns = [
    path(
        "weather/daily/",
        DailyWeatherAnalyticsAPIView.as_view(),
        name="daily-weather-analytics"
    ),
]