#!/usr/bin/env python
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from django.shortcuts import get_object_or_404

from customer.models import Customer
from order.models import Order, OrderStatus

# Simulate the view
pk = 1
customer = get_object_or_404(Customer, pk=pk, is_active=True)

# Get orders for this customer
customer_orders = Order.objects.filter(location__customer=customer).select_related(
    "location", "status"
)

print(f"Initial orders count: {customer_orders.count()}")

# Get all statuses for filter dropdown
all_statuses = OrderStatus.objects.all().order_by("name")

# Apply filters and sorting
filters = {
    "id": "",
    "location": "",
    "status": "",
}

# By default, select all statuses (using IDs for reliability)
selected_status_ids = list(all_statuses.values_list("id", flat=True))
selected_statuses = list(all_statuses.values_list("name", flat=True))

print(f"Selected status IDs: {selected_status_ids}")
print(f"Selected statuses: {selected_statuses}")

if filters["status"]:
    selected_statuses = [s.strip() for s in filters["status"].split(",")]
    selected_status_ids = list(
        all_statuses.filter(name__in=selected_statuses).values_list("id", flat=True)
    )

# Always apply the status filter (with all statuses by default)
print(f"About to filter by status_id__in={selected_status_ids}")
customer_orders = customer_orders.filter(status_id__in=selected_status_ids)

print(f"After status filter: {customer_orders.count()} orders")

if filters["id"]:
    customer_orders = customer_orders.filter(id__icontains=filters["id"])

if filters["location"]:
    customer_orders = customer_orders.filter(location_id=filters["location"])

# Apply sorting
orders_sort = "updated_at"
orders_order = "desc"

# Apply sort
if orders_order == "asc":
    customer_orders = customer_orders.order_by(orders_sort)
else:
    customer_orders = customer_orders.order_by(f"-{orders_sort}")

print(f"After sorting: {customer_orders.count()} orders")
print(f"Queryset: {customer_orders.query}")

# Check if queryset is truthy
print(f"Queryset is truthy: {bool(customer_orders)}")

# Try to evaluate it
print("\nActual orders:")
for order in customer_orders:
    print(f"  Order #{order.id}: Status = {order.status.name}")
