
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from django.contrib.gis.db.models.functions import Distance

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import Location, FavoriteLocation, LocationNote
from .serializers import (
    LocationSerializer,
    LocationNoteSerializer,
)


class LocationViewSet(viewsets.ModelViewSet):

    serializer_class = LocationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Location.objects.filter(
            user=self.request.user
        ).select_related("user")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def nearby(self, request):

        try:
            latitude = float(request.query_params["latitude"])
            longitude = float(request.query_params["longitude"])
            radius_km = float(
                request.query_params.get("radius_km", 10)
            )
        except (KeyError, ValueError, TypeError):
            raise ValidationError({
                "detail": (
                    "Provide valid latitude, longitude "
                    "and radius_km query parameters."
                )
            })

        if not -90 <= latitude <= 90:
            raise ValidationError({
                "latitude": "Latitude must be between -90 and 90."
            })

        if not -180 <= longitude <= 180:
            raise ValidationError({
                "longitude": "Longitude must be between -180 and 180."
            })

        if not 0 < radius_km <= 500:
            raise ValidationError({
                "radius_km": "Radius must be greater than 0 and at most 500 km."
            })

        point = Point(longitude, latitude, srid=4326)

        locations = (
            self.get_queryset()
            .filter(
                is_active=True,
                point__dwithin=(point, D(km=radius_km))
            )
            .annotate(distance=Distance("point", point))
            .order_by("distance")
        )

        serializer = self.get_serializer(locations, many=True)

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def favorites(self, request):

        favorite_ids = FavoriteLocation.objects.filter(
            user=request.user
        ).values_list("location_id", flat=True)

        locations = self.get_queryset().filter(
            id__in=favorite_ids
        )

        serializer = self.get_serializer(locations, many=True)

        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def favorite(self, request, pk=None):

        location = self.get_object()

        favorite, created = FavoriteLocation.objects.get_or_create(
            user=request.user,
            location=location
        )

        return Response(
            {
                "message": "Location added to favorites."
                if created else "Location is already a favorite.",
                "location_id": str(location.id),
            },
            status=status.HTTP_201_CREATED
            if created else status.HTTP_200_OK
        )

    @action(detail=True, methods=["delete"])
    def unfavorite(self, request, pk=None):

        location = self.get_object()

        deleted, _ = FavoriteLocation.objects.filter(
            user=request.user,
            location=location
        ).delete()

        if not deleted:
            return Response(
                {"message": "Location is not in your favorites."},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {"message": "Location removed from favorites."},
            status=status.HTTP_200_OK
        )


class LocationNoteViewSet(viewsets.ModelViewSet):

    serializer_class = LocationNoteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = LocationNote.objects.filter(
            user=self.request.user,
            location__user=self.request.user
        ).select_related("location")

        location_id = self.request.query_params.get("location")

        if location_id:
            queryset = queryset.filter(location_id=location_id)

        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
