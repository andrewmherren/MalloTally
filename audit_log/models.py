from django.conf import settings
from django.db import models


class UserLoginLog(models.Model):
    """Track user login and logout events"""

    ACTION_CHOICES = [
        ("login", "Login"),
        ("logout", "Logout"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        ordering = ["-timestamp"]
        permissions = [
            ("can_view_audit_log", "Can view audit logs"),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.timestamp}"
