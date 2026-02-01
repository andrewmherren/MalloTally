from django.contrib import admin

from .models import Order, OrderItem, OrderStatus


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    fields = ["inventory", "quantity", "unit_price"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(OrderStatus)
class OrderStatusAdmin(admin.ModelAdmin):
    list_display = ["name", "order", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name"]
    ordering = ["order"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "customer_name",
        "location",
        "status",
        "created_at",
        "is_active",
    ]
    list_filter = ["status", "created_at", "is_active"]
    search_fields = ["location__name", "location__customer__name"]
    readonly_fields = ["created_at", "confirmed_at", "shipped_at"]
    inlines = [OrderItemInline]

    def customer_name(self, obj):
        return obj.customer.name if obj.customer else "—"

    customer_name.short_description = "Customer"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ["id", "order", "inventory", "quantity", "unit_price", "created_at"]
    list_filter = ["created_at", "order__status"]
    search_fields = ["order__location__name", "inventory__sku"]
    readonly_fields = ["created_at", "updated_at"]
