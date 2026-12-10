
from django.urls import path

from .views import (
    WeatherAlertListCreateAPIView,
    WeatherAlertDetailAPIView,
    AlertEventListAPIView,
    MarkAlertEventReadAPIView,
)

urlpatterns = [
    path(
        "",
        WeatherAlertListCreateAPIView.as_view(),
        name="alert-list-create",
    ),
    path(
        "<uuid:id>/",
        WeatherAlertDetailAPIView.as_view(),
        name="alert-detail",
    ),
    path(
        "events/",
        AlertEventListAPIView.as_view(),
        name="alert-event-list",
    ),
    path(
        "events/<uuid:event_id>/read/",
        MarkAlertEventReadAPIView.as_view(),
        name="alert-event-read",
    ),
]
