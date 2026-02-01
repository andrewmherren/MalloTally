from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),  # admin URL
    path("", include("core.urls")),  # include your app URLs
    path("audit-logs/", include("audit_log.urls")),  # audit log URLs
    path("orders/", include("order.urls")),  # order URLs
]
