import logging

from celery import shared_task
from django.db import IntegrityError
from apps.locations.models import Location
from .open_meteo import refresh_location_weather

logger = logging.getLogger(__name__)


@shared_task
def refresh_location_weather_task(location_id):
    try:
        location = Location.objects.get(id=location_id, is_active=True)
    except Location.DoesNotExist:
        logger.info(
            "Skipping weather refresh; location %s no longer exists or is inactive.",
            location_id,
        )
        return {"skipped": True, "location_id": str(location_id)}

    try:
        weather = refresh_location_weather(location)
    except IntegrityError:
        if not Location.objects.filter(id=location_id).exists():
            logger.info(
                "Skipping weather save; location %s was deleted during API fetch.",
                location_id,
            )
            return {"skipped": True, "location_id": str(location_id)}
        raise

    return {
        "location_id": str(location.id),
        "weather_id": weather.id,
    }


@shared_task
def refresh_all_active_locations_task():
    location_ids = Location.objects.filter(
        is_active=True
    ).values_list("id", flat=True)

    dispatched_count = 0

    for location_id in location_ids:
        refresh_location_weather_task.delay(str(location_id))
        dispatched_count += 1

    logger.info(
        "Weather refresh dispatcher completed. "
        "Dispatched %s active locations.",
        dispatched_count,
    )

    return {
        "dispatched_count": dispatched_count,
    }
