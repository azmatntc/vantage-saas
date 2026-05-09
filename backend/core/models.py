import uuid
from django.db import models
from django.conf import settings


class Organization(models.Model):
    TIER_CHOICES = [
        ('free', 'Free'),
        ('growth', 'Growth'),
        ('enterprise', 'Enterprise'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default='free')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.tier})"

    class Meta:
        ordering = ['-created_at']


class TenantAwareModel(models.Model):
    """Abstract base for all tenant-scoped models."""
    org = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        db_index=True,
        related_name='+'
    )

    class Meta:
        abstract = True


class AuditLog(TenantAwareModel):
    ACTION_CHOICES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('EXPORT', 'Export'),
        ('QUERY', 'Query'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,   # ✅ Lazy reference to custom user model
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    resource_type = models.CharField(max_length=100)
    resource_id = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    payload_diff = models.JSONField(default=dict)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} on {self.resource_type}:{self.resource_id} by {self.user}"

    class Meta:
        ordering = ['-timestamp']
        indexes = [models.Index(fields=['org', 'timestamp'])]
