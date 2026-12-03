
from rest_framework import serializers
from django.contrib.gis.geos import Point

from .models import Location, FavoriteLocation, LocationNote


class LocationSerializer(serializers.ModelSerializer):

    latitude = serializers.FloatField(write_only=True)
    longitude = serializers.FloatField(write_only=True)

    coordinates = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = [
            "id",
            "name",
            "latitude",
            "longitude",
            "coordinates",
            "address",
            "city",
            "state",
            "country",
            "description",
            "category",
            "is_active",
            "distance_km",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "coordinates",
            "distance_km",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        latitude = attrs.get("latitude")
        longitude = attrs.get("longitude")

        if latitude is not None and not -90 <= latitude <= 90:
            raise serializers.ValidationError({
                "latitude": "Latitude must be between -90 and 90."
            })

        if longitude is not None and not -180 <= longitude <= 180:
            raise serializers.ValidationError({
                "longitude": "Longitude must be between -180 and 180."
            })

        if (latitude is None) != (longitude is None):
            raise serializers.ValidationError(
                "Latitude and longitude must be provided together."
            )

        if self.instance is None and (
            latitude is None or longitude is None
        ):
            raise serializers.ValidationError(
                "Latitude and longitude are required."
            )

        return attrs

    def get_coordinates(self, obj):
        return {
            "latitude": obj.point.y,
            "longitude": obj.point.x,
        }

    def get_distance_km(self, obj):
        distance = getattr(obj, "distance", None)

        if distance is None:
            return None

        return round(distance.km, 3)

    def create(self, validated_data):
        latitude = validated_data.pop("latitude")
        longitude = validated_data.pop("longitude")

        validated_data["point"] = Point(
            longitude,
            latitude,
            srid=4326
        )

        return super().create(validated_data)

    def update(self, instance, validated_data):
        latitude = validated_data.pop("latitude", None)
        longitude = validated_data.pop("longitude", None)

        if latitude is not None and longitude is not None:
            instance.point = Point(
                longitude,
                latitude,
                srid=4326
            )

        return super().update(instance, validated_data)


class LocationNoteSerializer(serializers.ModelSerializer):

    class Meta:
        model = LocationNote
        fields = [
            "id",
            "location",
            "title",
            "content",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_location(self, location):
        user = self.context["request"].user

        if location.user_id != user.id:
            raise serializers.ValidationError(
                "You cannot add notes to another user's location."
            )

        return location


class FavoriteLocationSerializer(serializers.ModelSerializer):

    location_name = serializers.CharField(
        source="location.name",
        read_only=True
    )

    class Meta:
        model = FavoriteLocation
        fields = [
            "id",
            "location",
            "location_name",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
