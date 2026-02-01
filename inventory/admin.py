from django.contrib import admin

from .models import (
    Color,
    Grade,
    Inventory,
    Type,
    TypeColor,
    TypeGrade,
    TypeWidth,
    Width,
)

admin.site.register(Type)
admin.site.register(Grade)
admin.site.register(Color)
admin.site.register(Width)


@admin.register(TypeGrade)
class TypeGradeAdmin(admin.ModelAdmin):
    list_display = ("type", "grade")
    list_filter = ("type",)
    search_fields = ("type__name", "grade__name")


@admin.register(TypeColor)
class TypeColorAdmin(admin.ModelAdmin):
    list_display = ("type", "color")
    list_filter = ("type",)
    search_fields = ("type__name", "color__name")


@admin.register(TypeWidth)
class TypeWidthAdmin(admin.ModelAdmin):
    list_display = ("type", "width")
    list_filter = ("type",)
    search_fields = ("type__name", "width__inches")


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = (
        "type",
        "grade",
        "color",
        "width",
        "sku",
        "quantity",
        "default_price",
        "bundle_square_footage",
        "is_active",
    )
    list_filter = ("type", "grade", "color", "width", "is_active")
    search_fields = ("sku",)
    ordering = ("type", "sku")
