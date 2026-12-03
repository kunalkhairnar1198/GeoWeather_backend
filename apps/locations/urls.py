
from rest_framework.routers import DefaultRouter

from .views import LocationViewSet, LocationNoteViewSet

router = DefaultRouter()

router.register(
    "locations",
    LocationViewSet,
    basename="locations"
)

router.register(
    "notes",
    LocationNoteViewSet,
    basename="location-notes"
)

urlpatterns = router.urls
