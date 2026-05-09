import uuid
from django.db import models
from django.conf import settings
from core.models import TenantAwareModel


class Dashboard(TenantAwareModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='dashboards'
    )
    is_public = models.BooleanField(default=False)
    embed_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-updated_at']


class Widget(TenantAwareModel):
    WIDGET_TYPE_CHOICES = [
        ('area_chart', 'Area Chart'),
        ('bar_chart', 'Bar Chart'),
        ('pie_chart', 'Pie Chart'),
        ('funnel_chart', 'Funnel Chart'),
        ('kpi_card', 'KPI Card'),
        ('table', 'Table'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name='widgets')
    widget_type = models.CharField(max_length=20, choices=WIDGET_TYPE_CHOICES)
    source = models.ForeignKey('ingestion.DataSource', on_delete=models.CASCADE, related_name='widgets')
    title = models.CharField(max_length=200)
    query_template = models.TextField(help_text="SQL with {{filter}} placeholders")
    visual_config = models.JSONField(default=dict, help_text="Chart colors, scales, etc.")
    position = models.JSONField(default=dict, help_text="Grid position: {x, y, w, h}")

    def __str__(self):
        return f"{self.title} ({self.widget_type})"

    class Meta:
        ordering = ['dashboard', 'id']


class QueryCache(models.Model):
    hash_key = models.CharField(max_length=64, unique=True, db_index=True)
    result_json = models.JSONField()
    cached_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def __str__(self):
        return f"Cache {self.hash_key[:16]}... expires {self.expires_at}"

    class Meta:
        ordering = ['-cached_at']
