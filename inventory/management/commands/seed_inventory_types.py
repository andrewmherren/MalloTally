from django.core.management.base import BaseCommand

from inventory.models import Color, Grade, InventoryType, Size


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        for name in ["plywood", "lumber", "flooring"]:
            InventoryType.objects.get_or_create(name=name)

        for g in ["A", "B", "C"]:
            Grade.objects.get_or_create(name=g)

        for c in ["red", "white"]:
            Color.objects.get_or_create(name=c)

        for s in [2, 4, 8, 10]:
            Size.objects.get_or_create(inches=s)

        self.stdout.write(self.style.SUCCESS("Seeded inventory data"))
