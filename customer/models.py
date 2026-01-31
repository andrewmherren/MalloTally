from django.db import models


class Contact(models.Model):
    """Contact information for individuals"""

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    title = models.CharField(max_length=50, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    class Meta:
        permissions = [
            ("can_view_contact", "Can view contact"),
            ("can_edit_contact", "Can edit contact"),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Address(models.Model):
    """Standard US address"""

    street_address_1 = models.CharField(max_length=255)
    street_address_2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2)  # US state abbreviation
    zip_code = models.CharField(max_length=10)

    class Meta:
        verbose_name_plural = "Addresses"
        permissions = [
            ("can_view_address", "Can view address"),
            ("can_edit_address", "Can edit address"),
        ]

    def __str__(self):
        return f"{self.street_address_1}, {self.city}, {self.state} {self.zip_code}"


class Location(models.Model):
    """Physical location that may have an address and contacts"""

    name = models.CharField(max_length=100)
    address = models.ForeignKey(
        Address,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="locations",
    )
    contacts = models.ManyToManyField(Contact, blank=True, related_name="locations")

    class Meta:
        permissions = [
            ("can_view_location", "Can view location"),
            ("can_edit_location", "Can edit location"),
        ]

    def __str__(self):
        return self.name


class Customer(models.Model):
    """Customer with optional locations, contacts, and address"""

    name = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    address = models.ForeignKey(
        Address,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customers",
    )
    locations = models.ManyToManyField(Location, blank=True, related_name="customers")
    contacts = models.ManyToManyField(Contact, blank=True, related_name="customers")

    class Meta:
        permissions = [
            ("can_view_customer", "Can view customer"),
            ("can_edit_customer", "Can edit customer"),
        ]

    def __str__(self):
        return self.name
