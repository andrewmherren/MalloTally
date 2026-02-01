#!/usr/bin/env python
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from customer.models import Customer
from order.models import Order, OrderStatus

# Get customer 1
customer = Customer.objects.get(pk=1)
print(f"Customer: {customer.name}")

# Get all statuses
all_statuses = OrderStatus.objects.all().order_by("name")
print(f"\nAll statuses: {[s.name for s in all_statuses]}")

# Get their orders with all statuses filter
selected_status_ids = list(all_statuses.values_list("id", flat=True))
print(f"Selected status IDs: {selected_status_ids}")

orders = Order.objects.filter(location__customer=customer).select_related(
    "location", "status"
)
orders = orders.filter(status_id__in=selected_status_ids)

print(f"\nOrders count: {orders.count()}")
for order in orders:
    print(
        f"  Order #{order.id}: Status ID={order.status_id}, Status Name = {order.status.name if order.status else 'NO STATUS'}, Location = {order.location.name}"
    )
