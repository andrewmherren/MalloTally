from django.contrib import admin

from .models import Color, Grade, InventoryItem, InventoryType, Size

admin.site.register(InventoryType)
admin.site.register(Grade)
admin.site.register(Color)
admin.site.register(Size)
admin.site.register(InventoryItem)
