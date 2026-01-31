from django.apps import AppConfig


class InventoryConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "inventory"

    def ready(self):
        from auditlog.registry import auditlog

        import inventory.signals

        from .models import Color, Grade, InventoryItem, Size, Type

        # Register models for audit logging
        auditlog.register(InventoryItem)
        auditlog.register(Type)
        auditlog.register(Grade)
        auditlog.register(Color)
        auditlog.register(Size)
