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
                "note": "Notify John Smith when order ships; prefers morning delivery windows.",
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
                "note": "Route invoices to Michael Brown; call ahead for dock access.",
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
                "note": "Notify Emily Davis on shipment; prefers red oak and white oak availability updates.",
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
                "note": "Requires purchase order on all shipments; notify James Wilson.",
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
                "note": "Prefers engineered white oak; alert Lisa Anderson for lead time changes.",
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
                "note": "Schedule deliveries after 9am; contact Jennifer Martinez for shipment confirmations.",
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
                "note": "Wants weekly inventory updates; notify Patricia Garcia for backorders.",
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
                "note": 'Notify Christopher Lee when order ships; prefers 4" solid hickory if available.',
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
                "note": "Requires FSC documentation; call Amanda White on shipment day.",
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
                "note": "Notify Daniel Martin for all deliveries; prefers bundled square footage details.",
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

        # Create customers with locations
        self.stdout.write("Creating customers with locations...")
        for i, company in enumerate(companies):
            # Create customer
            customer = Customer.objects.create(
                name=company["name"], note=company.get("note", "")
            )

            # Determine number of locations: first 5 get 1, rest get 2-3
            num_locations = 1 if i < 5 else (2 if i % 2 == 0 else 3)

            for loc_idx in range(num_locations):
                # Create address for location
                address_idx = (i * 2 + loc_idx) % len(addresses)
                location_addr = Address.objects.create(**addresses[address_idx])

                # Create location with descriptive name
                location_name = (
                    f"{company['name']} - Main Office"
                    if num_locations == 1
                    else f"{company['name']} - Location {loc_idx + 1}"
                )
                location = Location.objects.create(
                    customer=customer,
                    name=location_name,
                    address=location_addr,
                )

                # Add contacts to location
                for contact_data in company["contacts"]:
                    contact, _ = Contact.objects.get_or_create(**contact_data)
                    location.contacts.add(contact)

            # Also add contacts to customer level
            for contact_data in company["contacts"]:
                contact, _ = Contact.objects.get_or_create(**contact_data)
                customer.contacts.add(contact)

            location_text = (
                "location" if num_locations == 1 else f"{num_locations} locations"
            )
            self.stdout.write(
                f"✓ Created customer: {company['name']} with {location_text}"
            )

        self.stdout.write(self.style.SUCCESS("✓ Successfully seeded 10 test customers"))
