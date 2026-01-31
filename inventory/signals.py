from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_migrate
from django.dispatch import receiver

from .models import InventoryItem


@receiver(post_migrate)
def create_inventory_groups(sender, **kwargs):
    ct = ContentType.objects.get_for_model(InventoryItem)

    view_perm, _ = Permission.objects.get_or_create(
        codename="can_view_inventory",
        name="Can view inventory",
        content_type=ct,
    )
    edit_perm, _ = Permission.objects.get_or_create(
        codename="can_edit_inventory",
        name="Can edit inventory",
        content_type=ct,
    )

    viewer_group, _ = Group.objects.get_or_create(name="Viewer")
    editor_group, _ = Group.objects.get_or_create(name="Editor")

    viewer_group.permissions.add(view_perm)
    editor_group.permissions.add(view_perm, edit_perm)
