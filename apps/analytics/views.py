from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound

from apps.locations.models import Location

from .serializers import (
    AnalyticsQuerySerializer,
    WeatherAnalyticsResponseSerializer,
)

from .services import build_daily_weather_analytics


class DailyWeatherAnalyticsAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # 1. Validate query parameters.
        query_serializer = AnalyticsQuerySerializer(
            data=request.query_params
        )

        query_serializer.is_valid(raise_exception=True)

        filters = query_serializer.validated_data

        # 2. Check that the requested location belongs to this user.
        location_id = filters.get("location_id")

        if location_id:
            location_exists = Location.objects.filter(
                id=location_id,
                user=request.user,
                is_active=True
            ).exists()

            if not location_exists:
                raise NotFound("Location not found.")

        # 3. Execute analytics business logic.
        analytics_data = build_daily_weather_analytics(
            user=request.user,
            start_date=filters["start_date"],
            end_date=filters["end_date"],
            location_id=location_id,
        )

        # 4. Serialize the response.
        response_serializer = WeatherAnalyticsResponseSerializer(
            instance=analytics_data
        )

        # 5. Return JSON.
        return Response(response_serializer.data)