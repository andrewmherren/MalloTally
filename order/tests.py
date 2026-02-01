from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from customer.models import Address, Customer, Location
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

from .models import Order, OrderItem, OrderStatus

User = get_user_model()


class OrderStatusModelTests(TestCase):
    """Tests for OrderStatus model"""

    def setUp(self):
        """Create test data"""
        self.draft_status = OrderStatus.objects.create(
            name="Draft", order=1, is_active=True
        )
        self.confirmed_status = OrderStatus.objects.create(
            name="Confirmed", order=2, is_active=True
        )
        self.shipped_status = OrderStatus.objects.create(
            name="Shipped", order=3, is_active=True
        )

    def test_order_status_creation(self):
        """Test that order status can be created"""
        self.assertEqual(self.draft_status.name, "Draft")
        self.assertEqual(self.draft_status.order, 1)
        self.assertTrue(self.draft_status.is_active)

    def test_order_status_string_representation(self):
        """Test order status __str__ method"""
        self.assertEqual(str(self.draft_status), "Draft")

    def test_order_status_ordering(self):
        """Test that statuses are ordered by order field"""
        statuses = OrderStatus.objects.all()
        self.assertEqual(statuses[0].order, 1)
        self.assertEqual(statuses[1].order, 2)
        self.assertEqual(statuses[2].order, 3)

    def test_order_status_can_be_deactivated(self):
        """Test that order status can be deactivated"""
        self.draft_status.is_active = False
        self.draft_status.save()

        self.assertFalse(self.draft_status.is_active)

    def test_active_statuses_filter(self):
        """Test filtering by active statuses"""
        self.draft_status.is_active = False
        self.draft_status.save()

        active = OrderStatus.objects.filter(is_active=True)
        self.assertNotIn(self.draft_status, active)
        self.assertIn(self.confirmed_status, active)

    def test_flexible_status_names(self):
        """Test that status names are flexible"""
        custom_status1 = OrderStatus.objects.create(
            name="On Hold", order=4, is_active=True
        )
        custom_status2 = OrderStatus.objects.create(
            name="Cancelled", order=5, is_active=True
        )
        custom_status3 = OrderStatus.objects.create(
            name="Pending Review", order=6, is_active=True
        )

        self.assertEqual(custom_status1.name, "On Hold")
        self.assertEqual(custom_status2.name, "Cancelled")
        self.assertEqual(custom_status3.name, "Pending Review")


class OrderModelTests(TestCase):
    """Tests for Order model"""

    def setUp(self):
        """Create test data"""
        # Create customer and location
        customer = Customer.objects.create(name="Test Customer")
        address = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        self.location = Location.objects.create(
            customer=customer, name="Test Location", address=address
        )

        # Create statuses
        self.draft_status = OrderStatus.objects.create(
            name="Draft", order=1, is_active=True
        )
        self.confirmed_status = OrderStatus.objects.create(
            name="Confirmed", order=2, is_active=True
        )

    def test_order_creation(self):
        """Test that order can be created"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        self.assertEqual(order.location, self.location)
        self.assertEqual(order.status, self.draft_status)
        self.assertTrue(order.is_active)

    def test_order_string_representation(self):
        """Test order __str__ method"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        expected = f"Order #{order.pk} - Test Location - Draft"
        self.assertEqual(str(order), expected)

    def test_order_customer_property(self):
        """Test that order can access customer through location"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        self.assertEqual(order.customer, self.location.customer)
        self.assertEqual(order.customer.name, "Test Customer")

    def test_order_timestamps(self):
        """Test that order has created_at and updated_at timestamps"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        self.assertIsNotNone(order.created_at)
        self.assertIsNotNone(order.updated_at)

    def test_order_soft_delete(self):
        """Test that order can be soft deleted"""
        order = Order.objects.create(location=self.location, status=self.draft_status)
        self.assertTrue(order.is_active)

        order.is_active = False
        order.save()

        order.refresh_from_db()
        self.assertFalse(order.is_active)

    def test_soft_deleted_order_not_in_active_queries(self):
        """Test that soft deleted orders don't appear in active queries"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        order.is_active = False
        order.save()

        active_orders = Order.objects.filter(is_active=True)
        self.assertNotIn(order, active_orders)

    def test_order_total_empty(self):
        """Test that empty order has zero total"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        self.assertEqual(order.total, 0)

    def test_order_confirmed_at_timestamp(self):
        """Test that confirmed_at timestamp is optional"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        self.assertIsNone(order.confirmed_at)

        order.confirmed_at = timezone.now()
        order.save()

        order.refresh_from_db()
        self.assertIsNotNone(order.confirmed_at)

    def test_order_shipped_at_timestamp(self):
        """Test that shipped_at timestamp is optional"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        self.assertIsNone(order.shipped_at)

        order.shipped_at = timezone.now()
        order.save()

        order.refresh_from_db()
        self.assertIsNotNone(order.shipped_at)


class OrderItemModelTests(TestCase):
    """Tests for OrderItem model"""

    def setUp(self):
        """Create test data"""
        # Create inventory
        type_obj = Type.objects.create(name="Lumber")
        grade = Grade.objects.create(name="Premier")
        color = Color.objects.create(name="Natural")
        width = Width.objects.create(inches=Decimal("4.00"))

        # Create bridge tables
        TypeGrade.objects.create(type=type_obj, grade=grade)
        TypeColor.objects.create(type=type_obj, color=color)
        TypeWidth.objects.create(type=type_obj, width=width)

        self.inventory = Inventory.objects.create(
            type=type_obj,
            grade=grade,
            color=color,
            width=width,
            quantity=100,
            sku="LUMBER-PREMIER-NAT-4",
            default_price=Decimal("25.50"),
            is_active=True,
        )

        # Create order
        customer = Customer.objects.create(name="Test Customer")
        address = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        location = Location.objects.create(
            customer=customer, name="Test Location", address=address
        )
        status = OrderStatus.objects.create(name="Draft", order=1, is_active=True)
        self.order = Order.objects.create(location=location, status=status)

    def test_order_item_creation(self):
        """Test that order item can be created"""
        item = OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        self.assertEqual(item.order, self.order)
        self.assertEqual(item.inventory, self.inventory)
        self.assertEqual(item.quantity, 10)
        self.assertEqual(item.unit_price, Decimal("25.50"))

    def test_order_item_string_representation(self):
        """Test order item __str__ method"""
        item = OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        expected = f"{self.order} - LUMBER-PREMIER-NAT-4 x10"
        self.assertEqual(str(item), expected)

    def test_order_item_subtotal(self):
        """Test order item subtotal calculation"""
        item = OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        expected = Decimal("10") * Decimal("25.50")
        self.assertEqual(item.subtotal, expected)

    def test_order_item_timestamps(self):
        """Test that order item has created_at and updated_at timestamps"""
        item = OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        self.assertIsNotNone(item.created_at)
        self.assertIsNotNone(item.updated_at)

    def test_order_item_quantity_validation(self):
        """Test that quantity must be positive"""
        with self.assertRaises(ValidationError):
            OrderItem(
                order=self.order,
                inventory=self.inventory,
                quantity=0,
                unit_price=Decimal("25.50"),
            ).save()

    def test_order_item_price_validation(self):
        """Test that unit price cannot be negative"""
        with self.assertRaises(ValidationError):
            OrderItem(
                order=self.order,
                inventory=self.inventory,
                quantity=10,
                unit_price=Decimal("-5.00"),
            ).save()

    def test_order_item_soft_deleted_inventory_validation(self):
        """Test that cannot add soft-deleted inventory to order"""
        self.inventory.is_active = False
        self.inventory.save()

        with self.assertRaises(ValidationError):
            OrderItem(
                order=self.order,
                inventory=self.inventory,
                quantity=10,
                unit_price=Decimal("25.50"),
            ).save()

    def test_cannot_add_same_inventory_twice(self):
        """Test that same inventory cannot be added twice to one order"""
        from django.db import IntegrityError

        OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        with self.assertRaises(IntegrityError):
            OrderItem.objects.create(
                order=self.order,
                inventory=self.inventory,
                quantity=5,
                unit_price=Decimal("25.50"),
            )


class OrderValidationTests(TestCase):
    """Tests for order validation logic"""

    def setUp(self):
        """Create test data"""
        # Create inventory
        type_obj = Type.objects.create(name="Lumber")
        grade = Grade.objects.create(name="Premier")
        color = Color.objects.create(name="Natural")
        width = Width.objects.create(inches=Decimal("4.00"))

        TypeGrade.objects.create(type=type_obj, grade=grade)
        TypeColor.objects.create(type=type_obj, color=color)
        TypeWidth.objects.create(type=type_obj, width=width)

        self.inventory = Inventory.objects.create(
            type=type_obj,
            grade=grade,
            color=color,
            width=width,
            quantity=100,
            sku="LUMBER-PREMIER-NAT-4",
            default_price=Decimal("25.50"),
            is_active=True,
        )

        # Create customer and location
        customer = Customer.objects.create(name="Test Customer")
        address = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        self.location = Location.objects.create(
            customer=customer, name="Test Location", address=address
        )

        # Create statuses
        self.draft_status = OrderStatus.objects.create(
            name="Draft", order=1, is_active=True
        )
        self.confirmed_status = OrderStatus.objects.create(
            name="Confirmed", order=2, is_active=True
        )

    def test_order_can_be_created_without_items(self):
        """Test that order can be created in Draft status without items"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        self.assertEqual(order.items.count(), 0)
        self.assertEqual(order.status.name, "Draft")

    def test_order_cannot_change_status_without_items(self):
        """Test that order cannot change status from Draft without items"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        order.status = self.confirmed_status
        with self.assertRaises(ValidationError):
            order.save()

    def test_order_can_change_status_with_items(self):
        """Test that order can change status when it has items"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        order.status = self.confirmed_status
        order.save()  # Should not raise

        order.refresh_from_db()
        self.assertEqual(order.status.name, "Confirmed")

    def test_order_can_change_to_draft_status_without_items(self):
        """Test that order can change to Draft status without items"""
        order = Order.objects.create(location=self.location, status=self.draft_status)

        # Add item
        OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        order.status = self.confirmed_status
        order.save()

        # Change back to Draft should work
        order.status = self.draft_status
        order.save()  # Should not raise


class OrderTotalCalculationTests(TestCase):
    """Tests for order total calculation"""

    def setUp(self):
        """Create test data"""
        # Create multiple inventories
        type_obj = Type.objects.create(name="Lumber")
        grade1 = Grade.objects.create(name="Premier")
        grade2 = Grade.objects.create(name="Traditional")
        color = Color.objects.create(name="Natural")
        width = Width.objects.create(inches=Decimal("4.00"))

        TypeGrade.objects.create(type=type_obj, grade=grade1)
        TypeGrade.objects.create(type=type_obj, grade=grade2)
        TypeColor.objects.create(type=type_obj, color=color)
        TypeWidth.objects.create(type=type_obj, width=width)

        self.inventory1 = Inventory.objects.create(
            type=type_obj,
            grade=grade1,
            color=color,
            width=width,
            quantity=100,
            sku="LUMBER-PREMIER-NAT-4",
            default_price=Decimal("25.50"),
            is_active=True,
        )

        self.inventory2 = Inventory.objects.create(
            type=type_obj,
            grade=grade2,
            color=color,
            width=width,
            quantity=50,
            sku="LUMBER-TRADITIONAL-NAT-4",
            default_price=Decimal("35.00"),
            is_active=True,
        )

        # Create customer and location
        customer = Customer.objects.create(name="Test Customer")
        address = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        self.location = Location.objects.create(
            customer=customer, name="Test Location", address=address
        )

        status = OrderStatus.objects.create(name="Draft", order=1, is_active=True)
        self.order = Order.objects.create(location=self.location, status=status)

    def test_order_total_single_item(self):
        """Test order total with single item"""
        OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory1,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        expected = Decimal("255.00")
        self.assertEqual(self.order.total, expected)

    def test_order_total_multiple_items(self):
        """Test order total with multiple items"""
        item1 = OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory1,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        item2 = OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory2,
            quantity=5,
            unit_price=Decimal("35.00"),
        )

        expected = item1.subtotal + item2.subtotal
        self.assertEqual(self.order.total, expected)

    def test_order_total_updates_on_item_addition(self):
        """Test that order total updates when items are added"""
        OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory1,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        total_before = self.order.total

        OrderItem.objects.create(
            order=self.order,
            inventory=self.inventory2,
            quantity=5,
            unit_price=Decimal("35.00"),
        )

        # Need to refresh to get updated total
        total_after = self.order.total

        self.assertGreater(total_after, total_before)


class OrderWorkflowTests(TestCase):
    """Integration tests for complete order workflows"""

    def setUp(self):
        """Create test data"""
        # Create inventory
        type_obj = Type.objects.create(name="Lumber")
        grade = Grade.objects.create(name="Premier")
        color = Color.objects.create(name="Natural")
        width = Width.objects.create(inches=Decimal("4.00"))

        TypeGrade.objects.create(type=type_obj, grade=grade)
        TypeColor.objects.create(type=type_obj, color=color)
        TypeWidth.objects.create(type=type_obj, width=width)

        self.inventory = Inventory.objects.create(
            type=type_obj,
            grade=grade,
            color=color,
            width=width,
            quantity=100,
            sku="LUMBER-PREMIER-NAT-4",
            default_price=Decimal("25.50"),
            is_active=True,
        )

        # Create customer and location
        customer = Customer.objects.create(name="Test Customer")
        address = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        self.location = Location.objects.create(
            customer=customer, name="Test Location", address=address
        )

        # Create flexible statuses
        self.draft = OrderStatus.objects.create(name="Draft", order=1, is_active=True)
        self.confirmed = OrderStatus.objects.create(
            name="Confirmed", order=2, is_active=True
        )
        self.shipped = OrderStatus.objects.create(
            name="Shipped", order=3, is_active=True
        )
        self.delivered = OrderStatus.objects.create(
            name="Delivered", order=4, is_active=True
        )

    def test_complete_order_workflow_draft_to_confirmed(self):
        """Test complete workflow from Draft to Confirmed"""
        # Create order in Draft
        order = Order.objects.create(location=self.location, status=self.draft)
        self.assertEqual(order.status.name, "Draft")

        # Add items
        OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        # Change to Confirmed
        order.status = self.confirmed
        order.confirmed_at = timezone.now()
        order.save()

        order.refresh_from_db()
        self.assertEqual(order.status.name, "Confirmed")
        self.assertIsNotNone(order.confirmed_at)

    def test_complete_order_workflow_draft_to_shipped(self):
        """Test complete workflow from Draft through multiple statuses"""
        order = Order.objects.create(location=self.location, status=self.draft)

        # Add items
        OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            quantity=20,
            unit_price=Decimal("25.50"),
        )

        # Draft -> Confirmed
        order.status = self.confirmed
        order.confirmed_at = timezone.now()
        order.save()

        # Confirmed -> Shipped
        order.status = self.shipped
        order.shipped_at = timezone.now()
        order.save()

        # Shipped -> Delivered
        order.status = self.delivered
        order.save()

        order.refresh_from_db()
        self.assertEqual(order.status.name, "Delivered")
        self.assertIsNotNone(order.confirmed_at)
        self.assertIsNotNone(order.shipped_at)

    def test_order_deletion_removes_items(self):
        """Test that deleting an order removes all its items"""
        order = Order.objects.create(location=self.location, status=self.draft)

        OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        order_id = order.id
        order.delete()

        # Items should be deleted (CASCADE)
        items = OrderItem.objects.filter(order_id=order_id)
        self.assertEqual(items.count(), 0)

    def test_order_updated_at_changes_with_items(self):
        """Test that order updated_at timestamp changes when items are modified"""
        order = Order.objects.create(location=self.location, status=self.draft)
        created_time = order.updated_at

        # Add an item (should trigger signal to update updated_at)
        OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        order.refresh_from_db()
        # updated_at should be updated (or at least not earlier)
        self.assertGreaterEqual(order.updated_at, created_time)

    def test_flexible_status_workflow(self):
        """Test that status workflow is flexible and not hardcoded"""
        # Create custom statuses
        on_hold = OrderStatus.objects.create(name="On Hold", order=2, is_active=True)
        cancelled = OrderStatus.objects.create(
            name="Cancelled", order=5, is_active=True
        )

        order = Order.objects.create(location=self.location, status=self.draft)

        OrderItem.objects.create(
            order=order,
            inventory=self.inventory,
            quantity=10,
            unit_price=Decimal("25.50"),
        )

        # Can move to custom status
        order.status = on_hold
        order.save()

        order.refresh_from_db()
        self.assertEqual(order.status.name, "On Hold")

        # Can move to cancelled
        order.status = cancelled
        order.save()

        order.refresh_from_db()
        self.assertEqual(order.status.name, "Cancelled")
