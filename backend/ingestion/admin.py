from django.contrib import admin
from .models import DataSource, RawDataEvent


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'source_type', 'status', 'org', 'last_synced_at', 'created_at']
    list_filter = ['source_type', 'status']
    search_fields = ['name']
    readonly_fields = ['last_synced_at', 'created_at', 'schema']


@admin.register(RawDataEvent)
class RawDataEventAdmin(admin.ModelAdmin):
    list_display = ['id', 'source', 'org', 'created_at']
    list_filter = ['source']
    readonly_fields = ['id', 'data', 'created_at']
