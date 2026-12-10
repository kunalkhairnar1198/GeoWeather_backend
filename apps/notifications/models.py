
import uuid

from django.conf import settings
from django.db import models


class Notification(models.Model):

    class NotificationType(models.TextChoices):
        WEATHER_ALERT = "weather_alert", "Weather Alert"
        SYSTEM = "system", "System"
        GENERAL = "general", "General"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    # One alert event can generate at most one notification.
    alert_event = models.OneToOneField(
        "alerts.AlertEvent",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notification",
    )

    notification_type = models.CharField(
        max_length=30,
        choices=NotificationType.choices,
        default=NotificationType.GENERAL,
    )

    title = models.CharField(max_length=150)
    message = models.TextField()

    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications_notification"
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["user", "is_read"],
                name="notif_user_read_idx",
            ),
            models.Index(
                fields=["user", "-created_at"],
                name="notif_user_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.user.email}"
