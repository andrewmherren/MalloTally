from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),  # admin URL
    path("", include("core.urls")),  # include your app URLs
]
