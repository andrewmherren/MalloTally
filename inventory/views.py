from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Inventory


@login_required
@permission_required("inventory.can_view_inventory", raise_exception=True)
def inventory_list(request):
    items = Inventory.objects.select_related("type", "grade", "color", "size").all()

    # Get filter parameters
    type_filter = request.GET.get("type", "")
    grade_filter = request.GET.get("grade", "")
    color_filter = request.GET.get("color", "")
    size_filter = request.GET.get("size", "")
    sku_filter = request.GET.get("sku", "")

    # Apply filters
    if type_filter:
        items = items.filter(type__name__icontains=type_filter)
    if grade_filter:
        items = items.filter(grade__name__icontains=grade_filter)
    if color_filter:
        items = items.filter(color__name__icontains=color_filter)
    if size_filter:
        items = items.filter(size__inches__icontains=size_filter)
    if sku_filter:
        items = items.filter(sku__icontains=sku_filter)

    # Get sort parameters
    sort_by = request.GET.get("sort", "type__name")
    order = request.GET.get("order", "asc")

    # Apply sorting
    if order == "desc":
        sort_by = f"-{sort_by}"
    items = items.order_by(sort_by)

    context = {
        "items": items,
        "filters": {
            "type": type_filter,
            "grade": grade_filter,
            "color": color_filter,
            "size": size_filter,
            "sku": sku_filter,
        },
        "sort": request.GET.get("sort", "type__name"),
        "order": order,
    }

    return render(request, "inventory/inventory_list.html", context)


@login_required
@permission_required("inventory.can_edit_inventory", raise_exception=True)
def inventory_update(request, pk):
    item = get_object_or_404(Inventory, pk=pk)
    if request.method == "POST":
        # Update quantity and default_price from form
        item.quantity = request.POST.get("quantity", item.quantity)
        item.default_price = request.POST.get("default_price", item.default_price)
        item.save()
        return redirect("inventory_list")
    return render(request, "inventory/inventory_update.html", {"item": item})
