# core/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

# Create your views here.


@login_required
def dashboard(request):
    # Redirect to orders list
    return redirect("order_list")


def index(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return redirect("login")
