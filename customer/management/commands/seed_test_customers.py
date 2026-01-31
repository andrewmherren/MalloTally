from django.core.management.base import BaseCommand

from customer.models import Address, Contact, Customer, Location


class Command(BaseCommand):
    help = "Seed test customer data"

    def handle(self, *args, **options):
        self.stdout.write("Seeding test customers...")

        # Define sample data
        companies = [
            {
                "name": "Acme Construction",
                "contacts": [
                    {
                        "first_name": "John",
                        "last_name": "Smith",
                        "title": "Manager",
                        "phone": "5035550101",
                    },
                    {
                        "first_name": "Sarah",
                        "last_name": "Johnson",
                        "title": "Supervisor",
                        "phone": "5035550102",
                    },
                ],
            },
            {
                "name": "BuildRight Inc",
                "contacts": [
                    {
                        "first_name": "Michael",
                        "last_name": "Brown",
                        "title": "Owner",
                        "phone": "5035550201",
                    },
                ],
            },
            {
                "name": "Quality Builders",
                "contacts": [
                    {
                        "first_name": "Emily",
                        "last_name": "Davis",
                        "title": "Project Manager",
                        "phone": "5035550301",
                    },
                    {
                        "first_name": "David",
                        "last_name": "Miller",
                        "title": "Sales Rep",
                        "phone": "5035550302",
                    },
                ],
            },
            {
                "name": "Premier Contracting",
                "contacts": [
                    {
                        "first_name": "James",
                        "last_name": "Wilson",
                        "title": "CEO",
                        "phone": "5035550401",
                    },
                ],
            },
            {
                "name": "Elite Flooring Solutions",
                "contacts": [
                    {
                        "first_name": "Lisa",
                        "last_name": "Anderson",
                        "title": "Regional Manager",
                        "phone": "5035550501",
                    },
                    {
                        "first_name": "Robert",
                        "last_name": "Taylor",
                        "title": "Lead Installer",
                        "phone": "5035550502",
                    },
                ],
            },
            {
                "name": "Coastal Construction Group",
                "contacts": [
                    {
                        "first_name": "Jennifer",
                        "last_name": "Martinez",
                        "title": "Operations Manager",
                        "phone": "5035550601",
                    },
                ],
            },
            {
                "name": "Heritage Lumber Co",
                "contacts": [
                    {
                        "first_name": "William",
                        "last_name": "Thompson",
                        "title": "Sales Manager",
                        "phone": "5035550701",
                    },
                    {
                        "first_name": "Patricia",
                        "last_name": "Garcia",
                        "title": "Purchasing",
                        "phone": "5035550702",
                    },
                ],
            },
            {
                "name": "Modern Renovations",
                "contacts": [
                    {
                        "first_name": "Christopher",
                        "last_name": "Lee",
                        "title": "Founder",
                        "phone": "5035550801",
                    },
                ],
            },
            {
                "name": "Sustainable Building Partners",
                "contacts": [
                    {
                        "first_name": "Amanda",
                        "last_name": "White",
                        "title": "Green Building Specialist",
                        "phone": "5035550901",
                    },
                    {
                        "first_name": "Kevin",
                        "last_name": "Harris",
                        "title": "Compliance Officer",
                        "phone": "5035550902",
                    },
                ],
            },
            {
                "name": "Metropolitan Contracting",
                "contacts": [
                    {
                        "first_name": "Daniel",
                        "last_name": "Martin",
                        "title": "Business Development",
                        "phone": "5035551001",
                    },
                ],
            },
        ]

        addresses = [
            {
                "street_address_1": "123 Main St",
                "city": "Portland",
                "state": "OR",
                "zip_code": "97201",
            },
            {
                "street_address_1": "456 Oak Ave",
                "city": "Seattle",
                "state": "WA",
                "zip_code": "98101",
            },
            {
                "street_address_1": "789 Elm Rd",
                "city": "San Francisco",
                "state": "CA",
                "zip_code": "94101",
            },
            {
                "street_address_1": "321 Pine St",
                "city": "Los Angeles",
                "state": "CA",
                "zip_code": "90001",
            },
            {
                "street_address_1": "654 Birch Ln",
                "city": "Denver",
                "state": "CO",
                "zip_code": "80201",
            },
            {
                "street_address_1": "987 Cedar Dr",
                "city": "Austin",
                "state": "TX",
                "zip_code": "78701",
            },
            {
                "street_address_1": "147 Maple Ave",
                "city": "Chicago",
                "state": "IL",
                "zip_code": "60601",
            },
            {
                "street_address_1": "258 Spruce Way",
                "city": "Boston",
                "state": "MA",
                "zip_code": "02101",
            },
            {
                "street_address_1": "369 Ash Ct",
                "city": "Miami",
                "state": "FL",
                "zip_code": "33101",
            },
            {
                "street_address_1": "741 Walnut St",
                "city": "Phoenix",
                "state": "AZ",
                "zip_code": "85001",
            },
            {
                "street_address_1": "852 Hickory Rd",
                "city": "New York",
                "state": "NY",
                "zip_code": "10001",
            },
            {
                "street_address_1": "963 Chestnut Ln",
                "city": "Philadelphia",
                "state": "PA",
                "zip_code": "19101",
            },
        ]

        # Create simple customers (5)
        self.stdout.write("Creating simple customers...")
        for i, company in enumerate(companies[:5]):
            # Create customer address
            addr = Address.objects.create(**addresses[i])

            # Create customer
            customer = Customer.objects.create(name=company["name"], address=addr)

            # Create and link contact
            contact_data = company["contacts"][0]
            contact = Contact.objects.create(**contact_data)
            customer.contacts.add(contact)

            self.stdout.write(f"✓ Created simple customer: {company['name']}")

        # Create complex customers with locations (5)
        self.stdout.write("Creating complex customers with locations...")
        for i, company in enumerate(companies[5:], start=5):
            # Create customer address
            addr = Address.objects.create(**addresses[i])

            # Create customer
            customer = Customer.objects.create(name=company["name"], address=addr)

            # Create 2-3 locations with addresses and contacts
            num_locations = 2 if i % 2 == 0 else 3
            for loc_idx in range(num_locations):
                location_addr = Address.objects.create(**addresses[i + loc_idx])

                location = Location.objects.create(
                    name=f"{company['name']} - Location {loc_idx + 1}",
                    address=location_addr,
                )

                # Add contacts to location
                for contact_data in company["contacts"]:
                    contact, _ = Contact.objects.get_or_create(**contact_data)
                    location.contacts.add(contact)

                customer.locations.add(location)

                # Also add contacts to customer
                for contact_data in company["contacts"]:
                    contact, _ = Contact.objects.get_or_create(**contact_data)
                    customer.contacts.add(contact)

            self.stdout.write(
                f"✓ Created complex customer: {company['name']} with {num_locations} locations"
            )

        self.stdout.write(self.style.SUCCESS("✓ Successfully seeded 10 test customers"))
