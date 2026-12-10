
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WeatherAlert, AlertEvent
from .serializers import (
    WeatherAlertSerializer,
    AlertEventSerializer,
)


class WeatherAlertListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = WeatherAlertSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WeatherAlert.objects.filter(
            user=self.request.user
        ).select_related("location")

    def get_serializer_context(self):
        return {
            **super().get_serializer_context(),
            "request": self.request,
        }


class WeatherAlertDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = WeatherAlertSerializer
    permission_classes = [IsAuthenticated]

    lookup_field = "id"

    def get_queryset(self):
        return WeatherAlert.objects.filter(
            user=self.request.user
        ).select_related("location")

    def get_serializer_context(self):
        return {
            **super().get_serializer_context(),
            "request": self.request,
        }


class AlertEventListAPIView(generics.ListAPIView):
    serializer_class = AlertEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AlertEvent.objects.filter(
            alert__user=self.request.user
        ).select_related(
            "alert",
            "alert__location",
        )


class MarkAlertEventReadAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, event_id):
        event = get_object_or_404(
            AlertEvent,
            id=event_id,
            alert__user=request.user,
        )

        if not event.is_read:
            event.is_read = True
            event.read_at = timezone.now()
            event.save(update_fields=["is_read", "read_at"])

        return Response(
            AlertEventSerializer(event).data,
            status=status.HTTP_200_OK,
        )
