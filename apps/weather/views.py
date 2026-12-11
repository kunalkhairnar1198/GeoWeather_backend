from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError
from django.core.cache import cache


from apps.locations.models import Location

from .models import WeatherData, WeatherForecast
from .serializers import (
    WeatherDataSerializer,
    WeatherForecastSerializer,
)

from .tasks import refresh_location_weather_task


class CurrentWeatherAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, location_id):

        # Step 1: Verify that this location belongs to the user.
        location = get_object_or_404(
            Location,
            id=location_id,
            user=request.user
        )

        # Step 2: Generate a unique cache key.
        cache_key = f"weather:current:{location.id}"

        # Step 3: Check Redis first.
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return Response(cached_data)

        # Step 4: Cache miss - fetch data from PostgreSQL.
        weather = WeatherData.objects.filter(
            location=location,
            provider=WeatherData.Provider.OPEN_METEO
        ).first()

        if not weather:
            return Response(
                {
                    "message": "Weather data not available. Refresh weather first."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # Step 5: Serialize the database object.
        serializer = WeatherDataSerializer(weather)
        response_data = dict(serializer.data)

        # Step 6: Store the response in Redis for 5 minutes.
        cache.set(
            cache_key,
            response_data,
            timeout=300
        )

        # Step 7: Return the response.
        return Response(response_data)

class RefreshWeatherAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, location_id):

        location = get_object_or_404(
            Location,
            id=location_id,
            user=request.user
        )

        return Response(
            {
                "message": "Weather refresh queued.",
                "task_id": str(
                    refresh_location_weather_task.delay(str(location.id)).id
                ),
                "location_id": str(location.id),
            },
            status=status.HTTP_202_ACCEPTED
        )


class WeatherForecastAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, location_id):

        location = get_object_or_404(
            Location,
            id=location_id,
            user=request.user
        )

        forecast_type = request.query_params.get(
            "type",
            WeatherForecast.ForecastType.HOURLY
        )

        if forecast_type not in WeatherForecast.ForecastType.values:
            raise ValidationError({
                "type": "Choose either hourly or daily."
            })

        forecasts = WeatherForecast.objects.filter(
            location=location,
            provider=WeatherForecast.Provider.OPEN_METEO,
            forecast_type=forecast_type
        ).order_by("forecast_time")

        serializer = WeatherForecastSerializer(
            forecasts,
            many=True
        )

        return Response({
            "location": location.name,
            "forecast_type": forecast_type,
            "count": forecasts.count(),
            "results": serializer.data,
        })
