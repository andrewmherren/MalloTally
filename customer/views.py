from auditlog.models import LogEntry
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.contenttypes.models import ContentType
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from order.models import Order, OrderStatus

from .forms import AddressForm, ContactForm, CustomerForm, LocationForm
from .models import Address, Contact, Customer, Location


@login_required
@permission_required("customer.can_view_customer", raise_exception=True)
def customer_list(request):
    customers = Customer.objects.filter(is_active=True)

    # Get search parameter
    search = request.GET.get("search", "")

    # Apply search filter
    if search:
        customers = customers.filter(Q(name__icontains=search))

    # Pagination
    page_size_options = [25, 50, 100]
    try:
        page_size = int(request.GET.get("page_size", page_size_options[0]))
    except (TypeError, ValueError):
        page_size = page_size_options[0]
    if page_size not in page_size_options:
        page_size = page_size_options[0]

    paginator = Paginator(customers, page_size)
    page_number = request.GET.get("page")
    customers_page = paginator.get_page(page_number)

    base_query = request.GET.copy()
    base_query.pop("page", None)
    base_query_string = base_query.urlencode()

    query_params = request.GET.copy()
    query_params.pop("page", None)
    query_params.pop("page_size", None)

    context = {
        "customers": customers_page,
        "page_obj": customers_page,
        "paginator": paginator,
        "page_size": page_size,
        "page_size_options": page_size_options,
        "base_query": base_query_string,
        "query_params": query_params,
        "search": search,
        "has_edit_permission": request.user.has_perm("customer.can_edit_customer"),
    }

    return render(request, "customer/customer_list.html", context)


@login_required
@permission_required("customer.can_view_customer", raise_exception=True)
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk, is_active=True)

    # Get orders for this customer
    customer_orders = Order.objects.filter(location__customer=customer).select_related(
        "location", "status"
    )

    # Get all statuses for filter dropdown
    all_statuses = OrderStatus.objects.all().order_by("name")

    # Apply filters and sorting
    filters = {
        "id": request.GET.get("order_id", ""),
        "location": request.GET.get("location", ""),
        "status": request.GET.get("status", ""),
    }

    # By default, select all statuses (using IDs for reliability)
    selected_status_ids = list(all_statuses.values_list("id", flat=True))
    selected_statuses = list(all_statuses.values_list("name", flat=True))

    if filters["status"]:
        selected_statuses = [s.strip() for s in filters["status"].split(",")]
        selected_status_ids = list(
            all_statuses.filter(name__in=selected_statuses).values_list("id", flat=True)
        )

    # Always apply the status filter (with all statuses by default)
    customer_orders = customer_orders.filter(status_id__in=selected_status_ids)

    if filters["id"]:
        customer_orders = customer_orders.filter(id__icontains=filters["id"])

    if filters["location"]:
        customer_orders = customer_orders.filter(location_id=filters["location"])

    # Apply sorting
    orders_sort = request.GET.get("orders_sort", "updated_at")
    orders_order = request.GET.get("orders_order", "desc")

    # Validate sort field to prevent injection
    valid_sorts = [
        "id",
        "location__name",
        "status__name",
        "created_at",
        "updated_at",
    ]
    if orders_sort not in valid_sorts:
        orders_sort = "updated_at"

    # Apply sort
    if orders_order == "asc":
        customer_orders = customer_orders.order_by(orders_sort)
    else:
        customer_orders = customer_orders.order_by(f"-{orders_sort}")

    context = {
        "customer": customer,
        "customer_orders": customer_orders,
        "all_statuses": all_statuses,
        "selected_statuses": selected_statuses,
        "filters": filters,
        "orders_sort": orders_sort,
        "orders_order": orders_order,
        "has_edit_permission": request.user.has_perm("customer.can_edit_customer"),
    }

    return render(request, "customer/customer_detail.html", context)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST, instance=customer)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True, "name": customer.name})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def customer_note_update(request, pk):
    """Update customer note (AJAX)"""
    customer = get_object_or_404(Customer, pk=pk)

    import json

    data = json.loads(request.body)
    note = data.get("note", "")

    try:
        customer.note = note
        customer.save()

        return JsonResponse({"ok": True, "note": customer.note})

    except Exception as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def customer_create(request):
    form = CustomerForm(request.POST)
    if form.is_valid():
        customer = form.save()
        return JsonResponse({"ok": True, "id": customer.id})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def contact_update(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    form = ContactForm(request.POST, instance=contact)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def address_update(request, pk):
    address = get_object_or_404(Address, pk=pk)
    form = AddressForm(request.POST, instance=address)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def location_update(request, pk):
    location = get_object_or_404(Location, pk=pk)
    form = LocationForm(request.POST, instance=location)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True, "name": location.name})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def customer_contact_create(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = ContactForm(request.POST)
    if form.is_valid():
        contact = form.save()
        customer.contacts.add(contact)
        return JsonResponse({"ok": True, "contact_id": contact.id})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def location_contact_create(request, pk):
    location = get_object_or_404(Location, pk=pk)
    form = ContactForm(request.POST)
    if form.is_valid():
        contact = form.save()
        location.contacts.add(contact)
        return JsonResponse({"ok": True, "contact_id": contact.id})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def contact_remove_from_customer(request, customer_pk, contact_pk):
    customer = get_object_or_404(Customer, pk=customer_pk)
    contact = get_object_or_404(Contact, pk=contact_pk)
    customer.contacts.remove(contact)
    if contact.customers.count() == 0 and contact.locations.count() == 0:
        contact.delete()
    return JsonResponse({"ok": True})


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def contact_remove_from_location(request, location_pk, contact_pk):
    location = get_object_or_404(Location, pk=location_pk)
    contact = get_object_or_404(Contact, pk=contact_pk)
    location.contacts.remove(contact)
    if contact.customers.count() == 0 and contact.locations.count() == 0:
        contact.delete()
    return JsonResponse({"ok": True})


@login_required
@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def location_address_create(request, pk):
    location = get_object_or_404(Location, pk=pk)
    form = AddressForm(request.POST)
    if form.is_valid():
        address = form.save()
        location.address = address
        location.save()
        return JsonResponse({"ok": True, "address_id": address.id})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def location_address_delete(request, pk):
    location = get_object_or_404(Location, pk=pk)
    address = location.address
    location.address = None
    location.save()
    if address:
        address.delete()
    return JsonResponse({"ok": True})


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def customer_location_create(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = LocationForm(request.POST)
    if form.is_valid():
        location = form.save()
        customer.locations.add(location)
        return JsonResponse({"ok": True, "location_id": location.id})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def customer_location_delete(request, customer_pk, location_pk):
    customer = get_object_or_404(Customer, pk=customer_pk)
    location = get_object_or_404(Location, pk=location_pk)
    customer.locations.remove(location)
    if location.customers.count() == 0:
        location.delete()
    return JsonResponse({"ok": True})


@login_required
@permission_required("customer.can_edit_customer", raise_exception=True)
@require_POST
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk, is_active=True)
    customer.is_active = False
    customer.save()
    return JsonResponse({"ok": True})


@login_required
@permission_required("audit_log.can_view_audit_log", raise_exception=True)
@permission_required("customer.can_view_customer", raise_exception=True)
def customer_audit_log(request, pk):
    """Show audit log for a specific customer and related objects"""
    customer = get_object_or_404(Customer, pk=pk, is_active=True)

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

    # Get content types for customer-related models
    customer_content_type = ContentType.objects.get_for_model(Customer)
    contact_content_type = ContentType.objects.get_for_model(Contact)
    address_content_type = ContentType.objects.get_for_model(Address)
    location_content_type = ContentType.objects.get_for_model(Location)

    # Build filter for customer and directly related contacts
    filters = Q(content_type=customer_content_type, object_pk=str(customer.pk))

    # Add customer's contacts (many-to-many)
    customer_contact_ids = customer.contacts.values_list("pk", flat=True)
    if customer_contact_ids:
        filters |= Q(
            content_type=contact_content_type,
            object_pk__in=[str(cid) for cid in customer_contact_ids],
        )

    # Add customer's locations and their related objects
    customer_location_ids = customer.locations.values_list("pk", flat=True)
    if customer_location_ids:
        # Location changes
        filters |= Q(
            content_type=location_content_type,
            object_pk__in=[str(lid) for lid in customer_location_ids],
        )

        # Location contacts (via m2m)
        location_contact_ids = Contact.objects.filter(
            locations__customer=customer
        ).values_list("pk", flat=True)
        if location_contact_ids:
            filters |= Q(
                content_type=contact_content_type,
                object_pk__in=[str(cid) for cid in location_contact_ids],
            )

        # Location addresses
        location_address_ids = Address.objects.filter(
            locations__customer=customer
        ).values_list("pk", flat=True)
        if location_address_ids:
            filters |= Q(
                content_type=address_content_type,
                object_pk__in=[str(aid) for aid in location_address_ids],
            )

    log_entries = (
        LogEntry.objects.select_related("actor", "content_type")
        .filter(filters)
        .order_by("-timestamp")
    )

    log_entries = list(log_entries)
    for entry in log_entries:
        entry.parsed_changes = normalize_changes(entry.changes) if entry.changes else []

    context = {
        "customer": customer,
        "log_entries": log_entries,
    }

    return render(request, "customer/customer_audit_log.html", context)
