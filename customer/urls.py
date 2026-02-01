from django.urls import path

from . import views

urlpatterns = [
    path("", views.customer_list, name="customer_list"),
    path("create/", views.customer_create, name="customer_create"),
    path("<int:pk>/", views.customer_detail, name="customer_detail"),
    path("<int:pk>/delete/", views.customer_delete, name="customer_delete"),
    path("<int:pk>/update/", views.customer_update, name="customer_update"),
    path(
        "<int:pk>/note/update/", views.customer_note_update, name="customer_note_update"
    ),
    path("contacts/<int:pk>/update/", views.contact_update, name="contact_update"),
    path("addresses/<int:pk>/update/", views.address_update, name="address_update"),
    path("locations/<int:pk>/update/", views.location_update, name="location_update"),
    path(
        "<int:pk>/contacts/create/",
        views.customer_contact_create,
        name="customer_contact_create",
    ),
    path(
        "locations/<int:pk>/contacts/create/",
        views.location_contact_create,
        name="location_contact_create",
    ),
    path(
        "<int:customer_pk>/contacts/<int:contact_pk>/remove/",
        views.contact_remove_from_customer,
        name="contact_remove_from_customer",
    ),
    path(
        "locations/<int:location_pk>/contacts/<int:contact_pk>/remove/",
        views.contact_remove_from_location,
        name="contact_remove_from_location",
    ),
    path(
        "locations/<int:pk>/address/create/",
        views.location_address_create,
        name="location_address_create",
    ),
    path(
        "locations/<int:pk>/address/delete/",
        views.location_address_delete,
        name="location_address_delete",
    ),
    path(
        "<int:pk>/locations/create/",
        views.customer_location_create,
        name="customer_location_create",
    ),
    path(
        "<int:customer_pk>/locations/<int:location_pk>/delete/",
        views.customer_location_delete,
        name="customer_location_delete",
    ),
    path(
        "<int:pk>/audit-log/",
        views.customer_audit_log,
        name="customer_audit_log",
    ),
]
