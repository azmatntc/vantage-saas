from django.contrib import admin
from .models import Organization, AuditLog

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'tier', 'is_active', 'created_at']
    list_filter = ['tier', 'is_active']
    search_fields = ['name', 'slug']

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'action', 'resource_type', 'resource_id', 'user', 'ip_address']
    list_filter = ['action', 'resource_type']
    readonly_fields = ['timestamp', 'payload_diff']
