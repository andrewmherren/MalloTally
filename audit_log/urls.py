from django.urls import path

from . import views

urlpatterns = [
    path("", views.audit_log_list, name="audit_log_list"),
    path("<int:pk>/", views.audit_log_detail, name="audit_log_detail"),
    path("login-history/", views.all_login_history, name="all_login_history"),
    path("my-login-history/", views.my_login_history, name="my_login_history"),
]
