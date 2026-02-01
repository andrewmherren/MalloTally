from django.contrib.auth.decorators import login_required, permission_required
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

    context = {
        "customers": customers,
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
