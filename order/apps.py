from django.apps import AppConfig


class OrderConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "order"

    def ready(self):
        from auditlog.registry import auditlog

        import order.signals  # noqa: F401

        from .models import Order, OrderItem, OrderStatus

        # Register models for audit logging
        auditlog.register(Order)
        auditlog.register(OrderItem)
        auditlog.register(OrderStatus)
