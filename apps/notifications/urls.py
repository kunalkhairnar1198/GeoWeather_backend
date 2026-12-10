
from django.urls import path

from .views import (
    NotificationListAPIView,
    NotificationUnreadCountAPIView,
    MarkNotificationReadAPIView,
    MarkAllNotificationsReadAPIView,
)

urlpatterns = [
    path(
        "",
        NotificationListAPIView.as_view(),
        name="notification-list",
    ),
    path(
        "unread-count/",
        NotificationUnreadCountAPIView.as_view(),
        name="notification-unread-count",
    ),
    path(
        "mark-all-read/",
        MarkAllNotificationsReadAPIView.as_view(),
        name="notification-mark-all-read",
    ),
    path(
        "<uuid:notification_id>/read/",
        MarkNotificationReadAPIView.as_view(),
        name="notification-mark-read",
    ),
]
