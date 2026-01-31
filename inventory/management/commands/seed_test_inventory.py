from django.core.management.base import BaseCommand

from inventory.models import Color, Grade, InventoryItem, InventoryType, Size

try:
    from faker import Faker
except ImportError:
    Faker = None


class Command(BaseCommand):
    help = "Seed fake inventory items (dev only)"

    def handle(self, *args, **options):
        if not Faker:
            self.stdout.write(
                self.style.ERROR(
                    "Faker is not installed. Install it with `pip install -r requirements-dev.txt`"
                )
            )
            return

        fake = Faker()

        # Get all options from existing models
        types = list(InventoryType.objects.all())
        grades = list(Grade.objects.all())
        colors = list(Color.objects.all())
        sizes = list(Size.objects.all())

        if not types or not grades or not colors or not sizes:
            self.stdout.write(
                self.style.ERROR("Seed your InventoryType/Grade/Color/Size first")
            )
            return

        for _ in range(50):  # create 50 fake items
            InventoryItem.objects.create(
                type=fake.random_element(types),
                grade=fake.random_element(grades),
                color=fake.random_element(colors),
                size=fake.random_element(sizes),
                quantity=fake.random_int(min=1, max=100),
                sku=fake.bothify(text="??-####"),
            )

        self.stdout.write(self.style.SUCCESS("✅ Seeded 50 fake inventory items!"))
