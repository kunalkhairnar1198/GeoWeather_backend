from django.contrib import admin
from django.urls import path, include

from rest_framework_simplejwt.views import (
    
    TokenRefreshView,
)
from rest_framework_simplejwt.views import TokenBlacklistView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from rest_framework.permissions import AllowAny

from apps.accounts.view import CustomTokenObtainPairView

urlpatterns = [
    path("admin/", admin.site.urls),

    # Authentication
    path(
        "api/v1/auth/token/",
        CustomTokenObtainPairView.as_view(),
        name="token_obtain_pair",
    ),
    path(
    "api/v1/auth/logout/",
    TokenBlacklistView.as_view(),
    name="token_blacklist",
    ),
    path(
        "api/v1/auth/token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh",
    ),
    # Dashboard
    path(
        "api/v1/dashboard/",
        include("apps.dashboard.urls"),
    ),  

    # Locations
    path(
        "api/v1/",
        include("apps.locations.urls"),
    ),

    # Weather
    path(
        "api/v1/weather/",
        include("apps.weather.urls"),
    ),
    # Geocoding
    path(
        "api/v1/geocoding/",
        include("apps.geocoding.urls"),
    ),
    # Analytics
    path(
        "api/v1/analytics/",
        include("apps.analytics.urls")
    ),
    
    # Alerts
    path(
        "api/v1/alerts/",
        include("apps.alerts.urls"),
    ),
    #Notification
    path(
        "api/v1/notifications/",
        include("apps.notifications.urls"),
    ),
    # OpenAPI Schema & Swagger UI
    path(
        "api/v1/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),
    path(
    "api/v1/schema/",
    SpectacularAPIView.as_view(permission_classes=[AllowAny]),
    name="schema",
    ),
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/v1/redoc/",
        SpectacularRedocView.as_view(url_name="schema", permission_classes=[AllowAny]),
        name="redoc",
    ),
]
