from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_delete, post_migrate, post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import Order, OrderItem


@receiver(post_migrate)
def create_order_permissions(sender, app_config, **kwargs):
    """Create order-specific permissions for the order app."""
    if app_config and app_config.name != "order":
        return

    # Get or create Editor group
    editor_group, _ = Group.objects.get_or_create(name="Editor")

    # Get the order model content type
    order_ct = ContentType.objects.get_for_model(Order)

    # Define permissions to create
    permissions_to_add = [
        "can_view_order",
        "can_edit_order",
        "can_change_order_status",
    ]

    # Add permissions to the Editor group
    for perm_codename in permissions_to_add:
        try:
            permission = Permission.objects.get(
                content_type=order_ct, codename=perm_codename
            )
            editor_group.permissions.add(permission)
        except Permission.DoesNotExist:
            pass


@receiver(post_save, sender=OrderItem)
def update_order_on_item_save(sender, instance, **kwargs):
    """Update the parent Order's updated_at when an OrderItem is created or modified."""
    order = instance.order
    order.updated_at = timezone.now()
    order.save(update_fields=["updated_at"])


@receiver(post_delete, sender=OrderItem)
def update_order_on_item_delete(sender, instance, **kwargs):
    """Update the parent Order's updated_at when an OrderItem is deleted."""
    order = instance.order
    order.updated_at = timezone.now()
    order.save(update_fields=["updated_at"])
