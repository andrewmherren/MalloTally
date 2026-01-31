from django.apps import AppConfig


class CustomerConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "customer"

    def ready(self):
        from auditlog.registry import auditlog

        import customer.signals

        from .models import Address, Contact, Customer, Location

        # Register models for audit logging
        auditlog.register(Customer)
        auditlog.register(Contact)
        auditlog.register(Address)
        auditlog.register(Location)
