from auditlog.models import LogEntry
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.contenttypes.models import ContentType
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from customer.models import Customer, Location
from inventory.models import Inventory

from .models import Order, OrderItem, OrderStatus


@login_required
@permission_required("order.can_view_order", raise_exception=True)
def order_list(request):
    """List all active orders with column filtering and sorting"""
    orders = Order.objects.select_related("location", "status").filter(is_active=True)

    # Get filter parameters from GET
    id_filter = request.GET.get("id", "")
    customer_filter = request.GET.get("customer", "")
    location_filter = request.GET.get("location", "")
    # Default to showing only Draft and Confirmed orders
    status_filter = request.GET.get("status", "Draft,Confirmed")

    # Get sort parameters
    # Default: oldest first (ascending created_at) - oldest orders at top, newest at bottom
    sort_by = request.GET.get("sort", "created_at")
    order = request.GET.get("order", "asc")

    # Apply filters
    if id_filter:
        orders = orders.filter(id__icontains=id_filter)

    if customer_filter:
        orders = orders.filter(location__customer__name__icontains=customer_filter)

    if location_filter:
        orders = orders.filter(location__name__icontains=location_filter)

    if status_filter:
        # Handle multiple status filters (comma-separated or getlist)
        status_list = [s.strip() for s in status_filter.split(",") if s.strip()]
        if status_list:
            orders = orders.filter(status__name__in=status_list)

    # Apply sorting
    if order == "desc":
        sort_by = f"-{sort_by}"
    else:
        sort_by = sort_by.lstrip("-")

    orders = orders.order_by(sort_by)

    # Pagination
    page_size_options = [25, 50, 100]
    try:
        page_size = int(request.GET.get("page_size", page_size_options[0]))
    except (TypeError, ValueError):
        page_size = page_size_options[0]
    if page_size not in page_size_options:
        page_size = page_size_options[0]

    paginator = Paginator(orders, page_size)
    page_number = request.GET.get("page")
    orders_page = paginator.get_page(page_number)

    base_query = request.GET.copy()
    base_query.pop("page", None)
    base_query_string = base_query.urlencode()

    query_params = request.GET.copy()
    query_params.pop("page", None)
    query_params.pop("page_size", None)

    # Get all available statuses for multiselect
    all_statuses = OrderStatus.objects.filter(is_active=True).order_by("order")
    selected_statuses = [s.strip() for s in status_filter.split(",") if s.strip()]

    context = {
        "orders": orders_page,
        "page_obj": orders_page,
        "paginator": paginator,
        "page_size": page_size,
        "page_size_options": page_size_options,
        "base_query": base_query_string,
        "query_params": query_params,
        "filters": {
            "id": id_filter,
            "customer": customer_filter,
            "location": location_filter,
            "status": status_filter,
        },
        "all_statuses": all_statuses,
        "selected_statuses": selected_statuses,
        "sort": request.GET.get("sort", "created_at"),
        "order": order,
    }

    return render(request, "order/order_list.html", context)


@login_required
@permission_required("order.can_view_order", raise_exception=True)
def order_detail(request, pk):
    """Show detailed view of a specific order"""
    order = get_object_or_404(Order, pk=pk, is_active=True)
    has_edit_permission = request.user.has_perm("order.can_edit_order")

    # Get all active statuses for the dropdown
    statuses = OrderStatus.objects.filter(is_active=True).order_by("order")

    # Get available inventory for adding items
    available_inventory = Inventory.objects.filter(is_active=True)

    # Build customer purchase history for price defaults
    # Maps inventory_id -> last_unit_price for this customer at this location
    customer_price_history = {}

    # Get previous orders for this customer at this location
    previous_purchases = (
        OrderItem.objects.filter(
            order__location=order.location,
            order__is_active=True,
        )
        .exclude(order=order)  # Exclude items from current order
        .select_related("inventory")
        .order_by("-order__created_at")
    )

    # Get the most recent price for each inventory item
    seen_inventory = set()
    for item in previous_purchases:
        if item.inventory_id not in seen_inventory:
            customer_price_history[item.inventory_id] = float(item.unit_price)
            seen_inventory.add(item.inventory_id)

    # Convert to JSON for template (inventory_id -> price)
    import json

    customer_price_history_json = json.dumps(customer_price_history)

    context = {
        "order": order,
        "has_edit_permission": has_edit_permission,
        "statuses": statuses,
        "available_inventory": available_inventory,
        "customer_price_history": customer_price_history_json,
    }

    return render(request, "order/order_detail.html", context)


@login_required
@permission_required("audit_log.can_view_audit_log", raise_exception=True)
@permission_required("order.can_view_order", raise_exception=True)
def order_audit_log(request, pk):
    """Show audit log for a specific order and its items"""
    order = get_object_or_404(Order, pk=pk, is_active=True)

    def normalize_changes(changes):
        parsed = []
        if isinstance(changes, dict):
            for field, values in changes.items():
                if isinstance(values, (list, tuple)) and len(values) == 2:
                    old_value, new_value = values
                else:
                    old_value, new_value = "", values
                parsed.append(
                    {"field": field, "old_value": old_value, "new_value": new_value}
                )
        elif isinstance(changes, list):
            for item in changes:
                if isinstance(item, dict):
                    field = (
                        item.get("field")
                        or item.get("name")
                        or item.get("key")
                        or "value"
                    )
                    if "old" in item or "new" in item:
                        old_value = item.get("old")
                        new_value = item.get("new")
                    elif "old_value" in item or "new_value" in item:
                        old_value = item.get("old_value")
                        new_value = item.get("new_value")
                    elif "value" in item:
                        old_value = ""
                        new_value = item.get("value")
                    else:
                        old_value = ""
                        new_value = item
                    parsed.append(
                        {
                            "field": field,
                            "old_value": old_value,
                            "new_value": new_value,
                        }
                    )
                else:
                    parsed.append(
                        {"field": "value", "old_value": "", "new_value": item}
                    )
        return parsed

    order_content_type = ContentType.objects.get_for_model(Order)
    order_item_content_type = ContentType.objects.get_for_model(OrderItem)
    order_item_ids = list(order.items.values_list("pk", flat=True))
    order_label = f"Order #{order.pk}"

    filters = Q(content_type=order_content_type, object_pk=str(order.pk))

    item_filters = Q(content_type=order_item_content_type) & Q(
        object_repr__icontains=order_label
    )
    if order_item_ids:
        item_filters |= Q(
            content_type=order_item_content_type,
            object_pk__in=[str(item_id) for item_id in order_item_ids],
        )

    filters |= item_filters

    log_entries = (
        LogEntry.objects.select_related("actor", "content_type")
        .filter(filters)
        .order_by("-timestamp")
    )

    log_entries = list(log_entries)
    for entry in log_entries:
        entry.parsed_changes = normalize_changes(entry.changes) if entry.changes else []

    context = {
        "order": order,
        "log_entries": log_entries,
    }

    return render(request, "order/order_audit_log.html", context)


@login_required
@permission_required("order.can_edit_order", raise_exception=True)
def order_create(request):
    """Create a new order"""
    if request.method == "POST":
        location_id = request.POST.get("location")
        location = get_object_or_404(Location, pk=location_id)

        # Get draft status
        draft_status = OrderStatus.objects.get(name="Draft")

        # Create order
        order = Order.objects.create(location=location, status=draft_status)

        return redirect("order_detail", pk=order.pk)

    # Get customers and their locations
    customers = Customer.objects.filter(is_active=True)

    context = {
        "customers": customers,
    }

    return render(request, "order/order_create.html", context)


@login_required
@permission_required("order.can_edit_order", raise_exception=True)
@require_POST
def order_delete(request, pk):
    """Soft-delete an order"""
    order = get_object_or_404(Order, pk=pk)
    order.is_active = False
    order.save()
    return JsonResponse({"ok": True})


@login_required
@permission_required("order.can_edit_order", raise_exception=True)
@require_POST
def order_item_create(request, pk):
    """Add an item to an order (AJAX)"""
    order = get_object_or_404(Order, pk=pk, is_active=True)

    import json

    data = json.loads(request.body)
    inventory_id = data.get("inventory_id")
    quantity = data.get("quantity", 0)
    unit_price = data.get("unit_price")  # Optional: can be provided by frontend

    if not inventory_id or not quantity:
        return JsonResponse(
            {"ok": False, "error": "Missing inventory_id or quantity"}, status=400
        )

    try:
        inventory = Inventory.objects.get(pk=inventory_id, is_active=True)
        quantity = int(quantity)

        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        # Use provided unit_price, or get price for customer
        if unit_price is not None:
            unit_price = float(unit_price)
        else:
            customer = order.customer
            last_order_item = (
                OrderItem.objects.filter(
                    order__location__customers=customer, inventory=inventory
                )
                .order_by("-created_at")
                .first()
            )
            unit_price = (
                last_order_item.unit_price
                if last_order_item
                else inventory.default_price
            )

        # Create or update order item
        order_item, created = OrderItem.objects.get_or_create(
            order=order,
            inventory=inventory,
            defaults={"quantity": quantity, "unit_price": unit_price},
        )

        if not created:
            order_item.quantity = quantity
            order_item.unit_price = unit_price
            order_item.save()

        return JsonResponse(
            {
                "ok": True,
                "data": {
                    "item": {
                        "id": order_item.pk,
                        "quantity": order_item.quantity,
                        "unit_price": float(order_item.unit_price),
                        "subtotal": float(order_item.subtotal),
                        "inventory": {
                            "id": inventory.id,
                            "sku": inventory.sku,
                            "display_name": inventory.get_display_name(),
                            "type": inventory.type.name,
                            "grade": inventory.grade.name,
                            "color": inventory.color.name,
                            "width": str(inventory.width),
                            "bundle_square_footage": float(
                                inventory.bundle_square_footage
                            ),
                        },
                    },
                    "order_total": float(order.total),
                },
            }
        )

    except Inventory.DoesNotExist:
        return JsonResponse(
            {"ok": False, "error": "Inventory item not found"}, status=404
        )
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)


@login_required
@permission_required("order.can_edit_order", raise_exception=True)
@require_POST
def order_item_update(request, pk, item_pk):
    """Update an order item (AJAX)"""
    order = get_object_or_404(Order, pk=pk, is_active=True)
    order_item = get_object_or_404(OrderItem, pk=item_pk, order=order)

    import json

    data = json.loads(request.body)
    quantity = data.get("quantity")
    unit_price = data.get("unit_price")
    inventory_id = data.get("inventory_id")

    try:
        if inventory_id:
            order_item.inventory = Inventory.objects.get(
                pk=inventory_id, is_active=True
            )

        if quantity is not None:
            order_item.quantity = int(quantity)

        if unit_price is not None:
            order_item.unit_price = float(unit_price)

        order_item.save()

        return JsonResponse(
            {
                "ok": True,
                "data": {
                    "item": {
                        "id": order_item.pk,
                        "quantity": order_item.quantity,
                        "unit_price": float(order_item.unit_price),
                        "subtotal": float(order_item.subtotal),
                        "inventory": {
                            "id": order_item.inventory.id,
                            "sku": order_item.inventory.sku,
                            "display_name": order_item.inventory.get_display_name(),
                            "type": order_item.inventory.type.name,
                            "grade": order_item.inventory.grade.name,
                            "color": order_item.inventory.color.name,
                            "width": str(order_item.inventory.width),
                            "bundle_square_footage": float(
                                order_item.inventory.bundle_square_footage
                            ),
                        },
                    },
                    "order_total": float(order.total),
                },
            }
        )

    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)


@login_required
@permission_required("order.can_edit_order", raise_exception=True)
@require_POST
def order_item_delete(request, pk, item_pk):
    """Remove an item from an order (AJAX)"""
    order = get_object_or_404(Order, pk=pk, is_active=True)
    order_item = get_object_or_404(OrderItem, pk=item_pk, order=order)

    order_item.delete()

    return JsonResponse({"ok": True, "data": {"order_total": float(order.total)}})


@login_required
@permission_required("order.can_change_order_status", raise_exception=True)
@require_POST
def order_status_update(request, pk):
    """Update order status (AJAX)"""
    order = get_object_or_404(Order, pk=pk, is_active=True)

    import json

    data = json.loads(request.body)
    status_id = data.get("status_id")

    try:
        status = OrderStatus.objects.get(pk=status_id)

        # Validate order has items
        if status.name != "Draft" and not order.orderitem_set.exists():
            return JsonResponse(
                {"ok": False, "error": "Order must have at least 1 item"},
                status=400,
            )

        order.status = status

        # Set timestamps based on status
        if status.name == "Confirmed" and not order.confirmed_at:
            order.confirmed_at = timezone.now()

        if status.name == "Shipped" and not order.shipped_at:
            order.shipped_at = timezone.now()

        order.save()

        return JsonResponse(
            {
                "ok": True,
                "status_name": order.status.name,
                "confirmed_at": (
                    order.confirmed_at.isoformat() if order.confirmed_at else None
                ),
                "shipped_at": (
                    order.shipped_at.isoformat() if order.shipped_at else None
                ),
            }
        )

    except OrderStatus.DoesNotExist:
        return JsonResponse({"ok": False, "error": "Status not found"}, status=404)
    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)


@login_required
@permission_required("order.can_edit_order", raise_exception=True)
@require_POST
def order_note_update(request, pk):
    """Update order note (AJAX)"""
    order = get_object_or_404(Order, pk=pk, is_active=True)

    import json

    data = json.loads(request.body)
    note = data.get("note", "")

    try:
        order.note = note
        order.save()

        return JsonResponse({"ok": True, "note": order.note})

    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)
