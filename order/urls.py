from django.urls import path

from . import views

urlpatterns = [
    path("", views.order_list, name="order_list"),
    path("create/", views.order_create, name="order_create"),
    path("<int:pk>/", views.order_detail, name="order_detail"),
    path("<int:pk>/audit-log/", views.order_audit_log, name="order_audit_log"),
    path("<int:pk>/delete/", views.order_delete, name="order_delete"),
    path("<int:pk>/item/add/", views.order_item_create, name="order_item_create"),
    path(
        "<int:pk>/item/<int:item_pk>/update/",
        views.order_item_update,
        name="order_item_update",
    ),
    path(
        "<int:pk>/item/<int:item_pk>/delete/",
        views.order_item_delete,
        name="order_item_delete",
    ),
    path(
        "<int:pk>/status/update/", views.order_status_update, name="order_status_update"
    ),
    path("<int:pk>/note/update/", views.order_note_update, name="order_note_update"),
]
