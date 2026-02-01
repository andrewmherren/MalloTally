from django.core.management.base import BaseCommand

from inventory.models import (
    Color,
    Grade,
    Inventory,
    Size,
    Type,
    TypeColor,
    TypeGrade,
    TypeSize,
)


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding test inventory...")

        # Get or create grades, colors, sizes
        grade_na = Grade.objects.get(name="n/a")
        grade_a = Grade.objects.get(name="A")
        grade_b = Grade.objects.get(name="B")
        grade_c = Grade.objects.get(name="C")

        color_na = Color.objects.get(name="n/a")
        color_red = Color.objects.get(name="red")
        color_white = Color.objects.get(name="white")

        size_2 = Size.objects.get(inches=2)
        size_4 = Size.objects.get(inches=4)
        size_8 = Size.objects.get(inches=8)
        size_10 = Size.objects.get(inches=10)
        size_48 = Size.objects.get(inches=48)

        # Get types
        plywood_type = Type.objects.get(name="plywood")
        lumber_type = Type.objects.get(name="lumber")
        flooring_type = Type.objects.get(name="flooring")

        # Setup Plywood: n/a grade, n/a color, 48 size only
        TypeGrade.objects.get_or_create(type=plywood_type, grade=grade_na)
        TypeColor.objects.get_or_create(type=plywood_type, color=color_na)
        TypeSize.objects.get_or_create(type=plywood_type, size=size_48)

        inventory_created = 0
        plywood = Inventory.objects.get_or_create(
            type=plywood_type,
            grade=grade_na,
            color=color_na,
            size=size_48,
            defaults={
                "sku": "PLY-NA-NA-48",
                "default_price": 45.99,
                "quantity": 50,
            },
        )
        if plywood[1]:
            self.stdout.write(f"  ✓ Created {plywood[0]}")
            inventory_created += 1

        # Setup Lumber: n/a grade, n/a color, 48 size only
        TypeGrade.objects.get_or_create(type=lumber_type, grade=grade_na)
        TypeColor.objects.get_or_create(type=lumber_type, color=color_na)
        TypeSize.objects.get_or_create(type=lumber_type, size=size_48)

        lumber = Inventory.objects.get_or_create(
            type=lumber_type,
            grade=grade_na,
            color=color_na,
            size=size_48,
            defaults={
                "sku": "LUM-NA-NA-48",
                "default_price": 12.99,
                "quantity": 200,
            },
        )
        if lumber[1]:
            self.stdout.write(f"  ✓ Created {lumber[0]}")
            inventory_created += 1

        # Setup Flooring: all combinations of grade (A, B, C), color (red, white), size (2, 4, 8, 10)
        # Excluding: n/a grade, n/a color, 48 size
        flooring_grades = [grade_a, grade_b, grade_c]
        flooring_colors = [color_red, color_white]
        flooring_sizes = [size_2, size_4, size_8, size_10]

        # Create TypeGrade, TypeColor, TypeSize relationships for flooring
        for grade in flooring_grades:
            TypeGrade.objects.get_or_create(type=flooring_type, grade=grade)
        for color in flooring_colors:
            TypeColor.objects.get_or_create(type=flooring_type, color=color)
        for size in flooring_sizes:
            TypeSize.objects.get_or_create(type=flooring_type, size=size)

        # Create all combinations of flooring inventory
        base_prices = {"A": 25.99, "B": 18.99, "C": 12.99}

        for grade in flooring_grades:
            for color in flooring_colors:
                for size in flooring_sizes:
                    sku = f"FLR-{grade.name.upper()}-{color.name.upper()[:3]}-{size.inches}"
                    price = base_prices[grade.name]

                    flooring, created = Inventory.objects.get_or_create(
                        type=flooring_type,
                        grade=grade,
                        color=color,
                        size=size,
                        defaults={
                            "sku": sku,
                            "default_price": price,
                            "quantity": 100,
                        },
                    )
                    if created:
                        self.stdout.write(f"  ✓ Created {flooring}")
                        inventory_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"✓ Successfully seeded {inventory_created} inventory items"
            )
        )
