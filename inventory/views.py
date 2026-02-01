from auditlog.models import LogEntry
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.contenttypes.models import ContentType
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from order.models import OrderItem

from .models import Color, Grade, Inventory, Type, Width


@login_required
@permission_required("inventory.can_view_inventory", raise_exception=True)
def inventory_list(request):
    items = Inventory.objects.select_related("type", "grade", "color", "width").all()

    # Get filter parameters
    type_filter = request.GET.get("type", "")
    grade_filter = request.GET.get("grade", "")
    color_filter = request.GET.get("color", "")
    width_filter = request.GET.get("width", "")
    sku_filter = request.GET.get("sku", "")

    # Apply filters
    if type_filter:
        type_names = [t.strip() for t in type_filter.split(",") if t.strip()]
        items = items.filter(type__name__in=type_names)
    if grade_filter:
        grade_names = [g.strip() for g in grade_filter.split(",") if g.strip()]
        items = items.filter(grade__name__in=grade_names)
    if color_filter:
        color_names = [c.strip() for c in color_filter.split(",") if c.strip()]
        items = items.filter(color__name__in=color_names)
    if width_filter:
        width_inches = [s.strip() for s in width_filter.split(",") if s.strip()]
        items = items.filter(width__inches__in=width_inches)
    if sku_filter:
        items = items.filter(sku__icontains=sku_filter)

    # Get sort parameters
    sort_by = request.GET.get("sort", "type__name")
    order = request.GET.get("order", "asc")

    # Apply sorting
    if order == "desc":
        sort_by = f"-{sort_by}"
    items = items.order_by(sort_by)

    # Pagination
    page_size_options = [25, 50, 100]
    try:
        page_size = int(request.GET.get("page_size", page_size_options[0]))
    except (TypeError, ValueError):
        page_size = page_size_options[0]
    if page_size not in page_size_options:
        page_size = page_size_options[0]

    paginator = Paginator(items, page_size)
    page_number = request.GET.get("page")
    items_page = paginator.get_page(page_number)

    base_query = request.GET.copy()
    base_query.pop("page", None)
    base_query_string = base_query.urlencode()

    query_params = request.GET.copy()
    query_params.pop("page", None)
    query_params.pop("page_size", None)

    # Get all available options for multiselect
    all_types = Type.objects.all().order_by("name")
    all_grades = Grade.objects.all().order_by("name")
    all_colors = Color.objects.all().order_by("name")
    all_widths = Width.objects.all().order_by("inches")

    # Parse selected values - default to all options if not filtered
    selected_types = (
        [t.strip() for t in type_filter.split(",") if t.strip()]
        if type_filter
        else [t.name for t in all_types]
    )
    selected_grades = (
        [g.strip() for g in grade_filter.split(",") if g.strip()]
        if grade_filter
        else [g.name for g in all_grades]
    )
    selected_colors = (
        [c.strip() for c in color_filter.split(",") if c.strip()]
        if color_filter
        else [c.name for c in all_colors]
    )
    selected_widths = (
        [s.strip() for s in width_filter.split(",") if s.strip()]
        if width_filter
        else [w.inches for w in all_widths]
    )

    context = {
        "items": items_page,
        "page_obj": items_page,
        "paginator": paginator,
        "page_size": page_size,
        "page_size_options": page_size_options,
        "base_query": base_query_string,
        "query_params": query_params,
        "filters": {
            "type": type_filter,
            "grade": grade_filter,
            "color": color_filter,
            "width": width_filter,
            "sku": sku_filter,
        },
        "all_types": all_types,
        "all_grades": all_grades,
        "all_colors": all_colors,
        "all_widths": all_widths,
        "selected_types": selected_types,
        "selected_grades": selected_grades,
        "selected_colors": selected_colors,
        "selected_widths": selected_widths,
        "sort": request.GET.get("sort", "type__name"),
        "order": order,
    }

    return render(request, "inventory/inventory_list.html", context)


@login_required
@permission_required("inventory.can_view_inventory", raise_exception=True)
def inventory_detail(request, pk):
    """Show detailed view of a specific inventory item"""
    item = get_object_or_404(Inventory, pk=pk)
    has_edit_permission = request.user.has_perm("inventory.can_edit_inventory")

    order_items = (
        OrderItem.objects.select_related("order__location__customer", "order__status")
        .filter(inventory=item, order__is_active=True)
        .order_by("-order__updated_at")
    )

    context = {
        "item": item,
        "has_edit_permission": has_edit_permission,
        "order_items": order_items,
    }

    return render(request, "inventory/inventory_detail.html", context)


@login_required
@permission_required("inventory.can_edit_inventory", raise_exception=True)
def inventory_update(request, pk):
    """Update inventory quantity and price"""
    item = get_object_or_404(Inventory, pk=pk)

    if request.method == "POST":
        quantity = request.POST.get("quantity", item.quantity)
        default_price = request.POST.get("default_price", item.default_price)

        item.quantity = quantity
        item.default_price = default_price
        item.save()

        return render(
            request,
            "inventory/inventory_detail.html",
            {"item": item, "has_edit_permission": True, "saved": True},
        )

    context = {
        "item": item,
        "has_edit_permission": True,
    }

    return render(request, "inventory/inventory_detail.html", context)


@login_required
@permission_required("audit_log.can_view_audit_log", raise_exception=True)
@permission_required("inventory.can_view_inventory", raise_exception=True)
def inventory_audit_log(request, pk):
    """Show audit log for a specific inventory item, including quantity changes from orders"""
    item = get_object_or_404(Inventory, pk=pk)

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
            for change_item in changes:
                if isinstance(change_item, dict):
                    field = (
                        change_item.get("field")
                        or change_item.get("name")
                        or change_item.get("key")
                        or "value"
                    )
                    if "old" in change_item or "new" in change_item:
                        old_value = change_item.get("old")
                        new_value = change_item.get("new")
                    elif "old_value" in change_item or "new_value" in change_item:
                        old_value = change_item.get("old_value")
                        new_value = change_item.get("new_value")
                    elif "value" in change_item:
                        old_value = ""
                        new_value = change_item.get("value")
                    else:
                        old_value = ""
                        new_value = change_item
                    parsed.append(
                        {
                            "field": field,
                            "old_value": old_value,
                            "new_value": new_value,
                        }
                    )
                else:
                    parsed.append(
                        {"field": "value", "old_value": "", "new_value": change_item}
                    )
        return parsed

    # Get audit logs for the inventory item itself
    inventory_content_type = ContentType.objects.get_for_model(Inventory)
    inventory_filters = Q(content_type=inventory_content_type, object_pk=str(item.pk))

    # Get audit logs for OrderItems that reference this inventory
    # This captures when orders are created/updated/deleted with this inventory
    order_item_content_type = ContentType.objects.get_for_model(OrderItem)
    order_item_ids = item.order_items.values_list("pk", flat=True)

    order_item_filters = Q()
    if order_item_ids:
        order_item_filters = Q(
            content_type=order_item_content_type,
            object_pk__in=[str(oid) for oid in order_item_ids],
        )

    # Combine filters
    filters = inventory_filters
    if order_item_filters:
        filters |= order_item_filters

    log_entries = (
        LogEntry.objects.select_related("actor", "content_type")
        .filter(filters)
        .order_by("-timestamp")
    )

    log_entries = list(log_entries)
    for entry in log_entries:
        entry.parsed_changes = normalize_changes(entry.changes) if entry.changes else []

    context = {
        "item": item,
        "log_entries": log_entries,
    }

    return render(request, "inventory/inventory_audit_log.html", context)
