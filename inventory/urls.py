from django.urls import path

from . import views

urlpatterns = [
    path("", views.inventory_list, name="inventory_list"),
    path("<int:pk>/edit/", views.inventory_update, name="inventory_update"),
]
