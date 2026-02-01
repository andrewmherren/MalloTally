import random

from django.core.management.base import BaseCommand

from customer.models import Location
from inventory.models import Inventory
from order.models import Order, OrderItem, OrderStatus


class Command(BaseCommand):
    help = "Seed test orders for development"

    def handle(self, *args, **options):
        # Get or create statuses
        draft_status, _ = OrderStatus.objects.get_or_create(
            name="Draft", defaults={"order": 1}
        )
        confirmed_status, _ = OrderStatus.objects.get_or_create(
            name="Confirmed", defaults={"order": 2}
        )
        shipped_status, _ = OrderStatus.objects.get_or_create(
            name="Shipped", defaults={"order": 3}
        )

        # Get all available data
        locations = list(Location.objects.all())
        inventory_items = list(Inventory.objects.filter(is_active=True))

        if not locations:
            self.stdout.write(
                self.style.ERROR("Need at least one location to create orders")
            )
            return

        if not inventory_items:
            self.stdout.write(
                self.style.ERROR("Need at least one active inventory item")
            )
            return

        statuses = [draft_status, confirmed_status, shipped_status]

        # Create 10 random orders
        self.stdout.write("Creating 10 random test orders...")
        orders_created = 0

        for i in range(10):
            # Pick random location
            location = random.choice(locations)

            # Pick random status
            status = random.choice(statuses)

            # Create order
            order = Order.objects.create(location=location, status=status)

            # Add 1-5 random items to the order
            num_items = random.randint(1, min(5, len(inventory_items)))
            selected_items = random.sample(inventory_items, num_items)

            for item in selected_items:
                quantity = random.randint(1, 20)
                OrderItem.objects.create(
                    order=order,
                    inventory=item,
                    quantity=quantity,
                    unit_price=item.default_price,
                )

            customer_name = location.customer.name if location.customer else "Unknown"
            self.stdout.write(
                self.style.SUCCESS(
                    f"✓ Order #{order.id}: {customer_name} - {location.name} - {status.name} - {num_items} items"
                )
            )
            orders_created += 1

        self.stdout.write(
            self.style.SUCCESS(f"✓ Successfully created {orders_created} test orders")
        )
