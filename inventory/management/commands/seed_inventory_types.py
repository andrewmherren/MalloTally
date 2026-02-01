from decimal import Decimal

from django.core.management.base import BaseCommand

from inventory.models import Color, Grade, Type, Width


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding inventory types, grades, colors, and widths...")

        for name in ["plywood", "lumber", "solid flooring", "engineered flooring"]:
            Type.objects.get_or_create(name=name)
        self.stdout.write("  ✓ Types created")

        for g in [
            "n/a",
            "Rift & Quartered",
            "Premier",
            "Traditional",
            "Mountain Classic",
            "Clear",
            "Select and better",
            "#1 Common",
            "#2 Common",
            "#3 Common",
            "Standard NHLA",
            "Character",
        ]:
            Grade.objects.get_or_create(name=g)
        self.stdout.write("  ✓ Grades created")

        for c in [
            "n/a",
            "red oak",
            "white oak",
            "walnut",
            "hickory",
            "poplar",
            "cherry",
            "ash",
            "cypress",
        ]:
            Color.objects.get_or_create(name=c)
        self.stdout.write("  ✓ Colors created")

        for w in [
            Decimal("2.25"),
            Decimal("3.25"),
            Decimal("4.00"),
            Decimal("5.00"),
            Decimal("6.00"),
            Decimal("7.00"),
            Decimal("8.00"),
            Decimal("10.00"),
            Decimal("12.00"),
        ]:
            Width.objects.get_or_create(inches=w)
        self.stdout.write("  ✓ Widths created")

        self.stdout.write(self.style.SUCCESS("✓ Successfully seeded inventory types"))
