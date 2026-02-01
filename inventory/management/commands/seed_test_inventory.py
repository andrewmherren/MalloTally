from decimal import Decimal

from django.core.management.base import BaseCommand

from inventory.models import (
    Color,
    Grade,
    Inventory,
    Type,
    TypeColor,
    TypeGrade,
    TypeWidth,
    Width,
)


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding test inventory...")

        # Get or create grades, colors, widths
        grade_na = Grade.objects.get(name="n/a")
        grade_rift = Grade.objects.get(name="Rift & Quartered")
        grade_premier = Grade.objects.get(name="Premier")
        grade_traditional = Grade.objects.get(name="Traditional")
        grade_mountain = Grade.objects.get(name="Mountain Classic")
        grade_clear = Grade.objects.get(name="Clear")
        grade_select = Grade.objects.get(name="Select and better")
        grade_1_common = Grade.objects.get(name="#1 Common")
        grade_2_common = Grade.objects.get(name="#2 Common")
        grade_3_common = Grade.objects.get(name="#3 Common")
        grade_standard_nhla = Grade.objects.get(name="Standard NHLA")
        grade_character = Grade.objects.get(name="Character")

        color_na = Color.objects.get(name="n/a")
        color_red_oak = Color.objects.get(name="red oak")
        color_white_oak = Color.objects.get(name="white oak")
        color_walnut = Color.objects.get(name="walnut")
        color_hickory = Color.objects.get(name="hickory")
        color_poplar = Color.objects.get(name="poplar")
        color_cherry = Color.objects.get(name="cherry")
        color_ash = Color.objects.get(name="ash")
        color_cypress = Color.objects.get(name="cypress")

        width_2_25 = Width.objects.get(inches=Decimal("2.25"))
        width_3_25 = Width.objects.get(inches=Decimal("3.25"))
        width_4 = Width.objects.get(inches=Decimal("4.00"))
        width_5 = Width.objects.get(inches=Decimal("5.00"))
        width_6 = Width.objects.get(inches=Decimal("6.00"))
        width_7 = Width.objects.get(inches=Decimal("7.00"))
        width_8 = Width.objects.get(inches=Decimal("8.00"))
        width_10 = Width.objects.get(inches=Decimal("10.00"))
        width_12 = Width.objects.get(inches=Decimal("12.00"))

        # Get types
        plywood_type = Type.objects.get(name="plywood")
        lumber_type = Type.objects.get(name="lumber")
        solid_flooring_type = Type.objects.get(name="solid flooring")
        engineered_flooring_type = Type.objects.get(name="engineered flooring")

        # Setup Plywood: n/a grade, n/a color, all widths
        TypeGrade.objects.get_or_create(type=plywood_type, grade=grade_na)
        TypeColor.objects.get_or_create(type=plywood_type, color=color_na)
        for width in [
            width_2_25,
            width_3_25,
            width_4,
            width_5,
            width_6,
            width_7,
            width_8,
            width_10,
            width_12,
        ]:
            TypeWidth.objects.get_or_create(type=plywood_type, width=width)

        inventory_created = 0
        for width in [
            width_2_25,
            width_3_25,
            width_4,
            width_5,
            width_6,
            width_7,
            width_8,
            width_10,
            width_12,
        ]:
            width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
            plywood, created = Inventory.objects.get_or_create(
                type=plywood_type,
                grade=grade_na,
                color=color_na,
                width=width,
                defaults={
                    "sku": f"PLY-NA-NA-{width_label}",
                    "default_price": 45.99,
                    "quantity": 50,
                    "bundle_square_footage": Decimal("0.00"),
                },
            )
            if created:
                self.stdout.write(f"  ✓ Created {plywood}")
                inventory_created += 1

        # Setup Lumber: Standard NHLA for hardwoods; Cypress Select/Btr. & #2 Common
        lumber_hardwood_grades = [grade_standard_nhla]
        lumber_hardwood_colors = [
            color_red_oak,
            color_white_oak,
            color_poplar,
            color_cherry,
            color_walnut,
            color_hickory,
            color_ash,
        ]
        lumber_cypress_grades = [grade_select, grade_2_common]
        lumber_cypress_colors = [color_cypress]
        lumber_widths = [
            width_4,
            width_5,
            width_6,
            width_7,
            width_8,
            width_10,
            width_12,
        ]

        for grade in lumber_hardwood_grades + lumber_cypress_grades:
            TypeGrade.objects.get_or_create(type=lumber_type, grade=grade)
        for color in lumber_hardwood_colors + lumber_cypress_colors:
            TypeColor.objects.get_or_create(type=lumber_type, color=color)
        for width in lumber_widths:
            TypeWidth.objects.get_or_create(type=lumber_type, width=width)

        for grade in lumber_hardwood_grades:
            for color in lumber_hardwood_colors:
                for width in lumber_widths:
                    width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
                    lumber, created = Inventory.objects.get_or_create(
                        type=lumber_type,
                        grade=grade,
                        color=color,
                        width=width,
                        defaults={
                            "sku": f"LUM-{grade.name.upper().replace(' ', '')}-{color.name.upper().replace(' ', '')}-{width_label}",
                            "default_price": 12.99,
                            "quantity": 200,
                            "bundle_square_footage": Decimal("0.00"),
                        },
                    )
                    if created:
                        self.stdout.write(f"  ✓ Created {lumber}")
                        inventory_created += 1

        for grade in lumber_cypress_grades:
            for color in lumber_cypress_colors:
                for width in lumber_widths:
                    width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
                    lumber, created = Inventory.objects.get_or_create(
                        type=lumber_type,
                        grade=grade,
                        color=color,
                        width=width,
                        defaults={
                            "sku": f"LUM-{grade.name.upper().replace(' ', '')}-{color.name.upper().replace(' ', '')}-{width_label}",
                            "default_price": 12.99,
                            "quantity": 200,
                            "bundle_square_footage": Decimal("0.00"),
                        },
                    )
                    if created:
                        self.stdout.write(f"  ✓ Created {lumber}")
                        inventory_created += 1

        # Solid flooring (Red Oak, White Oak, Walnut, Hickory)
        solid_widths = [width_2_25, width_3_25, width_4, width_5]
        solid_bundle_sqft = {
            width_2_25: Decimal("19.5"),
            width_3_25: Decimal("19.0"),
            width_4: Decimal("23.5"),
            width_5: Decimal("23.5"),
        }

        solid_colors_full = [color_red_oak, color_white_oak]
        solid_grades_full = [
            grade_clear,
            grade_select,
            grade_rift,
            grade_1_common,
            grade_2_common,
            grade_3_common,
        ]

        solid_colors_limited = [color_walnut]
        solid_grades_limited = [grade_select, grade_1_common]

        solid_colors_character = [color_hickory]
        solid_grades_character = [grade_select, grade_character]

        for grade in solid_grades_full + solid_grades_limited + solid_grades_character:
            TypeGrade.objects.get_or_create(type=solid_flooring_type, grade=grade)
        for color in solid_colors_full + solid_colors_limited + solid_colors_character:
            TypeColor.objects.get_or_create(type=solid_flooring_type, color=color)
        for width in solid_widths:
            TypeWidth.objects.get_or_create(type=solid_flooring_type, width=width)

        for color in solid_colors_full:
            for grade in solid_grades_full:
                for width in solid_widths:
                    width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
                    flooring, created = Inventory.objects.get_or_create(
                        type=solid_flooring_type,
                        grade=grade,
                        color=color,
                        width=width,
                        defaults={
                            "sku": f"SFLR-{grade.name.upper().replace(' ', '')}-{color.name.upper().replace(' ', '')}-{width_label}",
                            "default_price": 25.99,
                            "quantity": 100,
                            "bundle_square_footage": solid_bundle_sqft[width],
                        },
                    )
                    if created:
                        self.stdout.write(f"  ✓ Created {flooring}")
                        inventory_created += 1

        for color in solid_colors_limited:
            for grade in solid_grades_limited:
                for width in solid_widths:
                    width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
                    flooring, created = Inventory.objects.get_or_create(
                        type=solid_flooring_type,
                        grade=grade,
                        color=color,
                        width=width,
                        defaults={
                            "sku": f"SFLR-{grade.name.upper().replace(' ', '')}-{color.name.upper().replace(' ', '')}-{width_label}",
                            "default_price": 25.99,
                            "quantity": 100,
                            "bundle_square_footage": solid_bundle_sqft[width],
                        },
                    )
                    if created:
                        self.stdout.write(f"  ✓ Created {flooring}")
                        inventory_created += 1

        for color in solid_colors_character:
            for grade in solid_grades_character:
                for width in solid_widths:
                    width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
                    flooring, created = Inventory.objects.get_or_create(
                        type=solid_flooring_type,
                        grade=grade,
                        color=color,
                        width=width,
                        defaults={
                            "sku": f"SFLR-{grade.name.upper().replace(' ', '')}-{color.name.upper().replace(' ', '')}-{width_label}",
                            "default_price": 25.99,
                            "quantity": 100,
                            "bundle_square_footage": solid_bundle_sqft[width],
                        },
                    )
                    if created:
                        self.stdout.write(f"  ✓ Created {flooring}")
                        inventory_created += 1

        # Engineered flooring (Red Oak, White Oak)
        engineered_widths = [width_2_25, width_3_25, width_4, width_5, width_6, width_7]
        engineered_bundle_sqft = {
            width_2_25: Decimal("23.5"),
            width_3_25: Decimal("23.0"),
            width_4: Decimal("28.0"),
            width_5: Decimal("23.5"),
            width_6: Decimal("21.0"),
            width_7: Decimal("24.5"),
        }

        engineered_colors_full = [color_red_oak, color_white_oak]
        engineered_grades_full = [
            grade_rift,
            grade_premier,
            grade_traditional,
            grade_mountain,
        ]

        for grade in engineered_grades_full:
            TypeGrade.objects.get_or_create(type=engineered_flooring_type, grade=grade)
        for color in engineered_colors_full + [color_walnut]:
            TypeColor.objects.get_or_create(type=engineered_flooring_type, color=color)
        for width in engineered_widths:
            TypeWidth.objects.get_or_create(type=engineered_flooring_type, width=width)

        for color in engineered_colors_full:
            for grade in engineered_grades_full:
                for width in engineered_widths:
                    width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
                    flooring, created = Inventory.objects.get_or_create(
                        type=engineered_flooring_type,
                        grade=grade,
                        color=color,
                        width=width,
                        defaults={
                            "sku": f"EFLR-{grade.name.upper().replace(' ', '')}-{color.name.upper().replace(' ', '')}-{width_label}",
                            "default_price": 29.99,
                            "quantity": 100,
                            "bundle_square_footage": engineered_bundle_sqft[width],
                        },
                    )
                    if created:
                        self.stdout.write(f"  ✓ Created {flooring}")
                        inventory_created += 1

        # Engineered Walnut (Premier, Traditional) widths: 3.25, 4, 5, 7
        engineered_walnut_widths = [width_3_25, width_4, width_5, width_7]
        engineered_walnut_grades = [grade_premier, grade_traditional]
        for grade in engineered_walnut_grades:
            TypeGrade.objects.get_or_create(type=engineered_flooring_type, grade=grade)
        for width in engineered_walnut_widths:
            TypeWidth.objects.get_or_create(type=engineered_flooring_type, width=width)

        for grade in engineered_walnut_grades:
            for width in engineered_walnut_widths:
                width_label = f"{width.inches:.2f}".rstrip("0").rstrip(".")
                flooring, created = Inventory.objects.get_or_create(
                    type=engineered_flooring_type,
                    grade=grade,
                    color=color_walnut,
                    width=width,
                    defaults={
                        "sku": f"EFLR-{grade.name.upper().replace(' ', '')}-{color_walnut.name.upper().replace(' ', '')}-{width_label}",
                        "default_price": 29.99,
                        "quantity": 100,
                        "bundle_square_footage": engineered_bundle_sqft[width],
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
