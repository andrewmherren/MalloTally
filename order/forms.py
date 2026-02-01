from django import forms

from customer.models import Customer, Location
from inventory.models import Inventory

from .models import Order, OrderItem


class OrderCreateForm(forms.ModelForm):
    customer = forms.ModelChoiceField(
        queryset=Customer.objects.filter(is_active=True),
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Customer",
    )

    location = forms.ModelChoiceField(
        queryset=Location.objects.none(),
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Location",
    )

    class Meta:
        model = Order
        fields = ["location"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set initial queryset for location to empty
        self.fields["location"].queryset = Location.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        if "location" in self.cleaned_data:
            location = self.cleaned_data["location"]
            if not location.is_active:
                raise forms.ValidationError("Location is inactive.")
        return cleaned_data


class OrderItemForm(forms.ModelForm):
    inventory = forms.ModelChoiceField(
        queryset=Inventory.objects.filter(is_active=True),
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Inventory Item",
    )

    class Meta:
        model = OrderItem
        fields = ["inventory", "quantity", "unit_price"]
        widgets = {
            "quantity": forms.NumberInput(
                attrs={"class": "form-control", "min": "1", "step": "1"}
            ),
            "unit_price": forms.NumberInput(
                attrs={"class": "form-control", "min": "0", "step": "0.01"}
            ),
        }
