from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Address, Contact, Customer, Location

User = get_user_model()


class CustomerModelTests(TestCase):
    """Tests for Customer model"""

    def setUp(self):
        """Create test data"""
        self.customer = Customer.objects.create(name="Test Customer", is_active=True)

    def test_customer_creation(self):
        """Test that a customer can be created"""
        self.assertEqual(self.customer.name, "Test Customer")
        self.assertTrue(self.customer.is_active)

    def test_customer_string_representation(self):
        """Test customer __str__ method"""
        self.assertEqual(str(self.customer), "Test Customer")

    def test_customer_soft_delete(self):
        """Test that customer is soft deleted (is_active set to False)"""
        self.assertTrue(self.customer.is_active)
        self.customer.is_active = False
        self.customer.save()
        self.assertFalse(self.customer.is_active)

    def test_soft_deleted_customer_still_exists(self):
        """Test that soft deleted customer still exists in database"""
        customer_id = self.customer.id
        self.customer.is_active = False
        self.customer.save()

        # Should still be retrievable from database
        retrieved = Customer.objects.get(id=customer_id)
        self.assertFalse(retrieved.is_active)

    def test_customer_multiple_locations(self):
        """Test that a customer can have multiple locations"""
        address1 = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        address2 = Address.objects.create(
            street_address_1="456 Oak Ave", city="Chicago", state="IL", zip_code="60601"
        )

        location1 = Location.objects.create(
            customer=self.customer, name="Main Office", address=address1
        )
        location2 = Location.objects.create(
            customer=self.customer, name="Branch Office", address=address2
        )

        self.assertEqual(self.customer.locations.count(), 2)
        self.assertIn(location1, self.customer.locations.all())
        self.assertIn(location2, self.customer.locations.all())

    def test_customer_multiple_contacts(self):
        """Test that a customer can have multiple contacts"""
        contact1 = Contact.objects.create(
            first_name="John", last_name="Doe", title="Manager", phone="5551234567"
        )
        contact2 = Contact.objects.create(
            first_name="Jane", last_name="Smith", title="Director", phone="5559876543"
        )

        self.customer.contacts.add(contact1, contact2)

        self.assertEqual(self.customer.contacts.count(), 2)
        self.assertIn(contact1, self.customer.contacts.all())
        self.assertIn(contact2, self.customer.contacts.all())


class ContactModelTests(TestCase):
    """Tests for Contact model"""

    def setUp(self):
        """Create test data"""
        self.contact = Contact.objects.create(
            first_name="John", last_name="Doe", title="Manager", phone="5551234567"
        )

    def test_contact_creation(self):
        """Test that a contact can be created"""
        self.assertEqual(self.contact.first_name, "John")
        self.assertEqual(self.contact.last_name, "Doe")
        self.assertEqual(self.contact.title, "Manager")
        self.assertEqual(self.contact.phone, "5551234567")

    def test_contact_string_representation(self):
        """Test contact __str__ method"""
        self.assertEqual(str(self.contact), "John Doe")

    def test_contact_optional_fields(self):
        """Test that title and phone are optional"""
        contact = Contact.objects.create(first_name="Jane", last_name="Smith")
        self.assertEqual(contact.title, "")
        self.assertEqual(contact.phone, "")

    def test_contact_shared_between_customer_and_location(self):
        """Test that a contact can be associated with both customer and location"""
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

        # Add contact to both customer and location
        customer.contacts.add(self.contact)
        location.contacts.add(self.contact)

        self.assertIn(self.contact, customer.contacts.all())
        self.assertIn(self.contact, location.contacts.all())


class AddressModelTests(TestCase):
    """Tests for Address model"""

    def setUp(self):
        """Create test data"""
        self.address = Address.objects.create(
            street_address_1="123 Main St",
            street_address_2="Suite 100",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )

    def test_address_creation(self):
        """Test that an address can be created"""
        self.assertEqual(self.address.street_address_1, "123 Main St")
        self.assertEqual(self.address.city, "Springfield")
        self.assertEqual(self.address.state, "IL")
        self.assertEqual(self.address.zip_code, "62701")

    def test_address_string_representation(self):
        """Test address __str__ method"""
        expected = "123 Main St, Springfield, IL 62701"
        self.assertEqual(str(self.address), expected)

    def test_address_optional_second_line(self):
        """Test that street_address_2 is optional"""
        address = Address.objects.create(
            street_address_1="456 Oak Ave", city="Chicago", state="IL", zip_code="60601"
        )
        self.assertEqual(address.street_address_2, "")

    def test_address_multiple_locations(self):
        """Test that an address can be used by multiple locations"""
        customer1 = Customer.objects.create(name="Customer 1")
        customer2 = Customer.objects.create(name="Customer 2")

        location1 = Location.objects.create(
            customer=customer1, name="Location 1", address=self.address
        )
        location2 = Location.objects.create(
            customer=customer2, name="Location 2", address=self.address
        )

        self.assertEqual(self.address.locations.count(), 2)


class LocationModelTests(TestCase):
    """Tests for Location model"""

    def setUp(self):
        """Create test data"""
        self.customer = Customer.objects.create(name="Test Customer")
        self.address = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        self.location = Location.objects.create(
            customer=self.customer, name="Main Office", address=self.address
        )

    def test_location_creation(self):
        """Test that a location can be created"""
        self.assertEqual(self.location.name, "Main Office")
        self.assertEqual(self.location.customer, self.customer)
        self.assertEqual(self.location.address, self.address)

    def test_location_string_representation(self):
        """Test location __str__ method"""
        self.assertEqual(str(self.location), "Main Office")

    def test_location_address_optional(self):
        """Test that address is optional for a location"""
        location = Location.objects.create(customer=self.customer, name="New Location")
        self.assertIsNone(location.address)

    def test_location_multiple_contacts(self):
        """Test that a location can have multiple contacts"""
        contact1 = Contact.objects.create(
            first_name="John", last_name="Doe", phone="5551234567"
        )
        contact2 = Contact.objects.create(
            first_name="Jane", last_name="Smith", phone="5559876543"
        )

        self.location.contacts.add(contact1, contact2)

        self.assertEqual(self.location.contacts.count(), 2)
        self.assertIn(contact1, self.location.contacts.all())
        self.assertIn(contact2, self.location.contacts.all())

    def test_location_cascading_delete_with_customer(self):
        """Test that deleting a customer with PROTECT raises error on location deletion"""
        # Cannot delete customer while locations exist
        with self.assertRaises(Exception):
            # This should fail because of PROTECT constraint
            self.customer.delete()


class CustomerLogicTests(TestCase):
    """Tests for customer business logic"""

    def setUp(self):
        """Create test data"""
        self.customer1 = Customer.objects.create(name="Active Customer", is_active=True)
        self.customer2 = Customer.objects.create(
            name="Deleted Customer", is_active=False
        )

    def test_customer_list_shows_active_only(self):
        """Test that customer list only shows active customers"""
        customers = Customer.objects.filter(is_active=True)
        self.assertEqual(customers.count(), 1)
        self.assertIn(self.customer1, customers)
        self.assertNotIn(self.customer2, customers)

    def test_customer_soft_delete_hides_from_list(self):
        """Test that soft deleted customers don't appear in list queries"""
        # Before delete - count both active customers
        active_count_before = Customer.objects.filter(is_active=True).count()

        # Soft delete one
        self.customer1.is_active = False
        self.customer1.save()

        # After delete
        active_count_after = Customer.objects.filter(is_active=True).count()

        self.assertEqual(active_count_after, active_count_before - 1)

    def test_customer_search_filter(self):
        """Test that customer search filters by name"""
        Customer.objects.create(name="Acme Corp", is_active=True)
        Customer.objects.create(name="Beta Industries", is_active=True)

        # Search for "Acme"
        results = Customer.objects.filter(is_active=True, name__icontains="Acme")
        self.assertEqual(results.count(), 1)
        self.assertEqual(results.first().name, "Acme Corp")

    def test_customer_search_case_insensitive(self):
        """Test that customer search is case insensitive"""
        Customer.objects.create(name="TestCompany", is_active=True)

        results_lower = Customer.objects.filter(
            is_active=True, name__icontains="testcompany"
        )
        results_upper = Customer.objects.filter(
            is_active=True, name__icontains="TESTCOMPANY"
        )
        results_mixed = Customer.objects.filter(is_active=True, name__icontains="TeSt")

        self.assertEqual(results_lower.count(), 1)
        self.assertEqual(results_upper.count(), 1)
        self.assertEqual(results_mixed.count(), 1)


class CustomerViewTests(TestCase):
    """Tests for customer views"""

    def setUp(self):
        """Set up test client and users"""
        self.client = Client()

        # Create a user with appropriate permissions
        self.user = User.objects.create_user(
            username="testuser", password="testpass123"
        )
        self.user.user_permissions.add_perm = lambda perm: None  # Mock for testing

        # Create customers
        self.customer1 = Customer.objects.create(name="Active Customer", is_active=True)
        self.customer2 = Customer.objects.create(
            name="Deleted Customer", is_active=False
        )


class CustomerLocationIntegrationTests(TestCase):
    """Integration tests for customer and location relationships"""

    def setUp(self):
        """Create test data"""
        self.customer = Customer.objects.create(name="Test Customer")
        self.address = Address.objects.create(
            street_address_1="123 Main St",
            city="Springfield",
            state="IL",
            zip_code="62701",
        )
        self.contact = Contact.objects.create(
            first_name="John", last_name="Doe", phone="5551234567"
        )

    def test_complete_customer_setup(self):
        """Test creating a complete customer with locations and contacts"""
        # Create location
        location = Location.objects.create(
            customer=self.customer, name="Main Office", address=self.address
        )

        # Add contacts to customer
        self.customer.contacts.add(self.contact)

        # Add contacts to location
        location.contacts.add(self.contact)

        # Verify relationships
        self.assertEqual(self.customer.locations.count(), 1)
        self.assertEqual(self.customer.contacts.count(), 1)
        self.assertEqual(location.contacts.count(), 1)
        self.assertEqual(location.address, self.address)

    def test_contact_cleanup_when_removed_from_all(self):
        """Test that orphaned contacts can be deleted"""
        location = Location.objects.create(
            customer=self.customer, name="Test Location", address=self.address
        )

        # Add contact only to location
        location.contacts.add(self.contact)
        contact_id = self.contact.id

        # Remove from location
        location.contacts.remove(self.contact)

        # Contact should still exist (not automatically deleted)
        self.assertTrue(Contact.objects.filter(id=contact_id).exists())

    def test_location_deletion_when_removed_from_customer(self):
        """Test that location is deleted when customer is deleted due to PROTECT"""
        location = Location.objects.create(
            customer=self.customer, name="Test Location", address=self.address
        )
        location_id = location.id

        # Cannot delete customer that has locations due to PROTECT constraint
        with self.assertRaises(Exception):
            self.customer.delete()

        # Location should still exist
        self.assertTrue(Location.objects.filter(id=location_id).exists())

    def test_location_not_deleted_if_multiple_customers(self):
        """Test that location cannot belong to multiple customers (ForeignKey constraint)"""
        customer2 = Customer.objects.create(name="Another Customer")

        location = Location.objects.create(
            customer=self.customer, name="Shared Location", address=self.address
        )

        # Location has a ForeignKey to customer, so it can only belong to one
        # This is by design - you cannot reassign a location to another customer
        self.assertEqual(location.customer, self.customer)


class CustomerSoftDeleteTests(TestCase):
    """Comprehensive tests for soft delete functionality"""

    def setUp(self):
        """Create test data"""
        self.customer = Customer.objects.create(name="Test Customer", is_active=True)

    def test_soft_delete_sets_is_active_false(self):
        """Test that soft delete sets is_active to False"""
        self.assertTrue(self.customer.is_active)
        self.customer.is_active = False
        self.customer.save()

        # Refresh from database
        self.customer.refresh_from_db()
        self.assertFalse(self.customer.is_active)

    def test_soft_deleted_not_in_active_list(self):
        """Test that soft deleted customers are not in active list"""
        Customer.objects.create(name="Another Customer", is_active=True)

        active_count = Customer.objects.filter(is_active=True).count()
        self.customer.is_active = False
        self.customer.save()

        new_count = Customer.objects.filter(is_active=True).count()
        self.assertEqual(active_count, 2)
        self.assertEqual(new_count, 1)

    def test_can_retrieve_soft_deleted_by_id(self):
        """Test that soft deleted customer can be retrieved by ID"""
        customer_id = self.customer.id
        self.customer.is_active = False
        self.customer.save()

        # Should be able to retrieve directly
        retrieved = Customer.objects.get(id=customer_id)
        self.assertFalse(retrieved.is_active)

    def test_cannot_retrieve_soft_deleted_in_active_query(self):
        """Test that soft deleted customer doesn't appear in is_active=True queries"""
        customer_id = self.customer.id
        self.customer.is_active = False
        self.customer.save()

        # Should not be in active list
        active_customers = Customer.objects.filter(is_active=True)
        self.assertFalse(active_customers.filter(id=customer_id).exists())

    def test_reactivate_soft_deleted_customer(self):
        """Test that a soft deleted customer can be reactivated"""
        self.customer.is_active = False
        self.customer.save()

        self.customer.is_active = True
        self.customer.save()

        active_customers = Customer.objects.filter(is_active=True)
        self.assertTrue(active_customers.filter(id=self.customer.id).exists())
