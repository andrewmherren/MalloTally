from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_migrate
from django.dispatch import receiver

from .models import Address, Contact, Customer, Location


@receiver(post_migrate)
def create_customer_groups(sender, **kwargs):
    """Create customer permissions and add to Viewer/Editor groups"""

    # Get or create permissions for each model
    contact_ct = ContentType.objects.get_for_model(Contact)
    address_ct = ContentType.objects.get_for_model(Address)
    location_ct = ContentType.objects.get_for_model(Location)
    customer_ct = ContentType.objects.get_for_model(Customer)

    # Contact permissions
    contact_view, _ = Permission.objects.get_or_create(
        codename="can_view_contact",
        name="Can view contact",
        content_type=contact_ct,
    )
    contact_edit, _ = Permission.objects.get_or_create(
        codename="can_edit_contact",
        name="Can edit contact",
        content_type=contact_ct,
    )

    # Address permissions
    address_view, _ = Permission.objects.get_or_create(
        codename="can_view_address",
        name="Can view address",
        content_type=address_ct,
    )
    address_edit, _ = Permission.objects.get_or_create(
        codename="can_edit_address",
        name="Can edit address",
        content_type=address_ct,
    )

    # Location permissions
    location_view, _ = Permission.objects.get_or_create(
        codename="can_view_location",
        name="Can view location",
        content_type=location_ct,
    )
    location_edit, _ = Permission.objects.get_or_create(
        codename="can_edit_location",
        name="Can edit location",
        content_type=location_ct,
    )

    # Customer permissions
    customer_view, _ = Permission.objects.get_or_create(
        codename="can_view_customer",
        name="Can view customer",
        content_type=customer_ct,
    )
    customer_edit, _ = Permission.objects.get_or_create(
        codename="can_edit_customer",
        name="Can edit customer",
        content_type=customer_ct,
    )

    # Get or create groups
    viewer_group, _ = Group.objects.get_or_create(name="Viewer")
    editor_group, _ = Group.objects.get_or_create(name="Editor")

    # Add view permissions to Viewer group
    viewer_group.permissions.add(
        contact_view,
        address_view,
        location_view,
        customer_view,
    )

    # Add all permissions to Editor group
    editor_group.permissions.add(
        contact_view,
        contact_edit,
        address_view,
        address_edit,
        location_view,
        location_edit,
        customer_view,
        customer_edit,
    )
