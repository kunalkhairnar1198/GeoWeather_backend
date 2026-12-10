
import os

from celery import Celery


# Tell Celery which Django settings module to use.
os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "WEATHER.settings"
)

# Create the Celery application.
app = Celery("WEATHER")

# Read configuration from Django settings.
# All Celery settings use the CELERY_ prefix.
app.config_from_object(
    "django.conf:settings",
    namespace="CELERY"
)

# Automatically discover tasks.py inside installed Django apps.
app.autodiscover_tasks()
