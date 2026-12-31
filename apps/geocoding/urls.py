from django.urls import path

from .views import ReverseGeocodingAPIView
from .views_search import ForwardGeocodingAPIView

urlpatterns = [
    path(
        "reverse/",
        ReverseGeocodingAPIView.as_view(),
        name="reverse-geocoding",
    ),
    path(
        "search/",
        ForwardGeocodingAPIView.as_view(),
        name="forward-geocoding",
    ),
]