from django.core.exceptions import ValidationError
from django.db import models

from customer.models import Location
from inventory.models import Inventory


class OrderStatus(models.Model):
    """Customizable order status values"""

    name = models.CharField(max_length=50, unique=True)
    order = models.PositiveIntegerField()  # For sorting statuses
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "Order Statuses"
        permissions = [
            ("can_view_order", "Can view order"),
            ("can_edit_order", "Can edit order"),
        ]

    def __str__(self):
        return self.name


class Order(models.Model):
    """Order belonging to a customer location"""

    location = models.ForeignKey(
        Location, on_delete=models.PROTECT, related_name="orders"
    )
    status = models.ForeignKey(
        OrderStatus, on_delete=models.PROTECT, related_name="orders"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    note = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)  # Soft delete

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("can_view_order", "Can view order"),
            ("can_edit_order", "Can edit order"),
            ("can_change_order_status", "Can change order status"),
        ]

    def __str__(self):
        return f"Order #{self.pk} - {self.location.name} - {self.status.name}"

    def clean(self):
        """Validate that order has at least 1 item before changing status from Draft"""
        # Only check items if order already exists (has a primary key)
        if self.pk and self.status.name != "Draft" and not self.items.exists():
            raise ValidationError(
                "Order must have at least 1 item before changing status."
            )

    def save(self, *args, **kwargs):
        """Run clean before saving"""
        self.clean()
        super().save(*args, **kwargs)

    @property
    def total(self):
        """Calculate total price of all items"""
        return sum(item.subtotal for item in self.items.all())

    @property
    def customer(self):
        """Get customer - location belongs to exactly one customer"""
        return self.location.customer


class OrderItem(models.Model):
    """Bridge table linking Order to Inventory with pricing"""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    inventory = models.ForeignKey(
        Inventory, on_delete=models.PROTECT, related_name="order_items"
    )

    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        unique_together = ("order", "inventory")  # Can't add same item twice

    def __str__(self):
        return f"{self.order} - {self.inventory.sku} x{self.quantity}"

    @property
    def subtotal(self):
        """Calculate subtotal for this item"""
        return self.quantity * self.unit_price

    @property
    def total_square_footage(self):
        """Calculate total square footage for this item"""
        return self.quantity * self.inventory.bundle_square_footage

    def clean(self):
        """Validate quantity and price"""
        if self.quantity <= 0:
            raise ValidationError("Quantity must be positive")
        if self.unit_price < 0:
            raise ValidationError("Unit price cannot be negative")
        if self.inventory.is_active is False:
            raise ValidationError(
                "Cannot add soft-deleted inventory items to new orders"
            )

    def save(self, *args, **kwargs):
        """Run clean before saving"""
        self.clean()
        super().save(*args, **kwargs)
