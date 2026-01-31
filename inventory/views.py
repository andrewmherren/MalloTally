from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import InventoryItem


@login_required
@permission_required("inventory.view_inventoryitem", raise_exception=True)
def inventory_list(request):
    items = InventoryItem.objects.all()
    return render(request, "inventory/inventory_list.html", {"items": items})


@login_required
@permission_required("inventory.change_inventoryitem", raise_exception=True)
def inventory_update(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    if request.method == "POST":
        # super simple example, you’ll probably want a ModelForm
        item.quantity = request.POST.get("quantity", item.quantity)
        item.save()
        return redirect("inventory_list")
    return render(request, "inventory/inventory_update.html", {"item": item})
