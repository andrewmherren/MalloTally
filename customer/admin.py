from django.contrib import admin

from .models import Address, Contact, Customer, Location


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "title", "phone")
    search_fields = ("first_name", "last_name", "phone")
    list_filter = ("title",)


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("street_address_1", "city", "state", "zip_code")
    search_fields = ("street_address_1", "city", "zip_code")
    list_filter = ("state",)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "customer", "address")
    search_fields = ("name", "customer__name")
    list_filter = ("customer",)
    filter_horizontal = ("contacts",)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    search_fields = ("name",)
    filter_horizontal = ("contacts",)
    list_filter = ("is_active",)
