from django.contrib import admin

from .models import (
    Color,
    Grade,
    InventoryItem,
    Size,
    Type,
    TypeColor,
    TypeGrade,
    TypeSize,
)

admin.site.register(Type)
admin.site.register(Grade)
admin.site.register(Color)
admin.site.register(Size)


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


@admin.register(TypeSize)
class TypeSizeAdmin(admin.ModelAdmin):
    list_display = ("type", "size")
    list_filter = ("type",)
    search_fields = ("type__name", "size__inches")


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ("type", "grade", "color", "size", "sku", "quantity")
    list_filter = ("type", "grade", "color", "size")
    search_fields = ("sku",)
    ordering = ("type", "sku")
