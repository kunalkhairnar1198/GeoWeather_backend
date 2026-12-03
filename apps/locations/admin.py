
from django.contrib import admin

from .models import Location, FavoriteLocation, LocationNote


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "user",
        "category",
        "city",
        "country",
        "is_active",
        "created_at",
    )

    list_filter = ("category", "is_active", "country")
    search_fields = ("name", "address", "city", "user__email")
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(FavoriteLocation)
class FavoriteLocationAdmin(admin.ModelAdmin):

    list_display = ("user", "location", "created_at")
    search_fields = ("user__email", "location__name")


@admin.register(LocationNote)
class LocationNoteAdmin(admin.ModelAdmin):

    list_display = ("title", "user", "location", "created_at")
    search_fields = ("title", "user__email", "location__name")
