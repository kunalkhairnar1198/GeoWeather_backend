
import uuid

from django.conf import settings
from django.contrib.gis.db import models


class Location(models.Model):

    class Category(models.TextChoices):
        HOME = "home", "Home"
        OFFICE = "office", "Office"
        TRAVEL = "travel", "Travel"
        OTHER = "other", "Other"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="locations"
    )

    name = models.CharField(max_length=150)

    # Geographic point: X = longitude, Y = latitude
    point = models.PointField(
        srid=4326,
        geography=True,
        spatial_index=True
    )

    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)

    description = models.TextField(blank=True)

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "locations_location"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.name} - {self.user.email}"


class FavoriteLocation(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorite_locations"
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name="favorited_by"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "locations_favorite"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "location"],
                name="unique_user_favorite_location"
            )
        ]

    def __str__(self):
        return f"{self.user.email} - {self.location.name}"


class LocationNote(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="location_notes"
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name="notes"
    )

    title = models.CharField(max_length=150)
    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "locations_note"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
