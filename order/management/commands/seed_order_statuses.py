from django.core.management.base import BaseCommand

from order.models import OrderStatus


class Command(BaseCommand):
    help = "Seed initial order statuses"

    def handle(self, *args, **options):
        statuses = [
            {"name": "Draft", "order": 1},
            {"name": "Confirmed", "order": 2},
            {"name": "Shipped", "order": 3},
            {"name": "Cancelled", "order": 4},
        ]

        for status_data in statuses:
            status, created = OrderStatus.objects.get_or_create(
                name=status_data["name"],
                defaults={"order": status_data["order"]},
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created status "{status.name}"'))
            else:
                self.stdout.write(
                    self.style.WARNING(f'Status "{status.name}" already exists')
                )

        self.stdout.write(self.style.SUCCESS("Successfully seeded order statuses"))
