import uuid
from django.db import models
from core.models import TenantAwareModel


class DataSource(TenantAwareModel):
    SOURCE_TYPE_CHOICES = [
        ('csv', 'CSV Upload'),
        ('api', 'REST API'),
        ('webhook', 'Webhook'),
        ('database', 'Database'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('error', 'Error'),
        ('syncing', 'Syncing'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPE_CHOICES)
    config = models.JSONField(default=dict, help_text="Connection parameters (encrypt secrets in production)")
    schema = models.JSONField(default=dict, blank=True, help_text="Inferred column types")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    last_synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.source_type})"

    class Meta:
        ordering = ['-created_at']


class RawDataEvent(TenantAwareModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name='events')
    data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Event {self.id} from {self.source.name}"

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['org', 'created_at']),
            # GIN index on data is added via a migration RunSQL for PostgreSQL
        ]
