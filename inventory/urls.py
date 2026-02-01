from django.urls import path

from . import views

urlpatterns = [
    path("", views.inventory_list, name="inventory_list"),
    path("<int:pk>/", views.inventory_detail, name="inventory_detail"),
    path("<int:pk>/update/", views.inventory_update, name="inventory_update"),
    path("<int:pk>/audit-log/", views.inventory_audit_log, name="inventory_audit_log"),
]
