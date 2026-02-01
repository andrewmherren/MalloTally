#!/usr/bin/env python
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from order.models import OrderStatus

all_statuses = OrderStatus.objects.all().order_by("name")
selected_status_ids = list(all_statuses.values_list("id", flat=True))
selected_statuses = list(all_statuses.values_list("name", flat=True))

print("All statuses from DB:")
for s in all_statuses:
    print(f"  ID={s.id}, Name='{s.name}'")

print(f"\nSelected status IDs: {selected_status_ids}")
print(f"Selected status names: {selected_statuses}")

# Now test the filter
from customer.models import Customer
from order.models import Order

customer = Customer.objects.get(pk=1)
orders = Order.objects.filter(location__customer=customer)
print(f"\nOrders before status filter: {orders.count()}")
for o in orders:
    print(f"  {o.id}: status_id={o.status_id}")

orders_filtered = orders.filter(status_id__in=selected_status_ids)
print(
    f"\nOrders after status_id__in={selected_status_ids} filter: {orders_filtered.count()}"
)
for o in orders_filtered:
    print(f"  {o.id}: status_id={o.status_id}")
