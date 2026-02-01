from django.core.management.base import BaseCommand

from inventory.models import Color, Grade, Size, Type


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding inventory types, grades, colors, and sizes...")

        for name in ["plywood", "lumber", "flooring"]:
            Type.objects.get_or_create(name=name)
        self.stdout.write("  ✓ Types created")

        for g in ["n/a", "A", "B", "C"]:
            Grade.objects.get_or_create(name=g)
        self.stdout.write("  ✓ Grades created")

        for c in ["n/a", "red", "white"]:
            Color.objects.get_or_create(name=c)
        self.stdout.write("  ✓ Colors created")

        for s in [2, 4, 8, 10, 48]:
            Size.objects.get_or_create(inches=s)
        self.stdout.write("  ✓ Sizes created")

        self.stdout.write(self.style.SUCCESS("✓ Successfully seeded inventory types"))
