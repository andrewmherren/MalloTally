from django import forms
from django.core.validators import RegexValidator

from .models import Address, Contact, Customer, Location

phone_validator = RegexValidator(
    regex=r"^\d{10}$",
    message="Phone number must be exactly 10 digits.",
)

state_validator = RegexValidator(
    regex=r"^[A-Za-z]{2}$",
    message="State must be a 2-letter code.",
)

zip_validator = RegexValidator(
    regex=r"^\d{5}(-\d{4})?$",
    message="ZIP code must be 5 digits or 5+4 format.",
)


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ["name"]


class ContactForm(forms.ModelForm):
    phone = forms.CharField(required=False, validators=[phone_validator])

    class Meta:
        model = Contact
        fields = ["first_name", "last_name", "title", "phone"]

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "") or ""
        digits = "".join(ch for ch in phone if ch.isdigit())
        if digits:
            if len(digits) != 10:
                raise forms.ValidationError("Phone number must be exactly 10 digits.")
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        return ""


class AddressForm(forms.ModelForm):
    state = forms.CharField(validators=[state_validator])
    zip_code = forms.CharField(validators=[zip_validator])

    class Meta:
        model = Address
        fields = [
            "street_address_1",
            "street_address_2",
            "city",
            "state",
            "zip_code",
        ]


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ["name"]
