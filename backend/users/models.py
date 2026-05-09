import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


ROLE_PERMISSIONS = {
    'owner':   ['manage_billing', 'delete_data_source', 'create_dashboard', 'view_reports'],
    'admin':   ['delete_data_source', 'create_dashboard', 'view_reports'],
    'analyst': ['create_dashboard', 'view_reports'],
    'viewer':  ['view_reports'],
}


class User(AbstractUser):
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('admin', 'Admin'),
        ('analyst', 'Analyst'),
        ('viewer', 'Viewer'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(
        'core.Organization',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='members'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='viewer')
    avatar_url = models.URLField(blank=True)

    def has_permission(self, permission: str) -> bool:
        """Check if this user's role grants the given permission."""
        return permission in ROLE_PERMISSIONS.get(self.role, [])

    def __str__(self):
        return f"{self.email} ({self.role})"

    class Meta:
        ordering = ['email']
