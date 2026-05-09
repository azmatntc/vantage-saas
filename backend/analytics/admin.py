from django.contrib import admin
from .models import Dashboard, Widget, QueryCache


@admin.register(Dashboard)
class DashboardAdmin(admin.ModelAdmin):
    list_display = ['name', 'org', 'is_public', 'created_by', 'created_at']
    list_filter = ['is_public', 'org']
    search_fields = ['name']
    readonly_fields = ['embed_token', 'created_at', 'updated_at']


@admin.register(Widget)
class WidgetAdmin(admin.ModelAdmin):
    list_display = ['title', 'widget_type', 'dashboard', 'org']
    list_filter = ['widget_type']
    search_fields = ['title']


@admin.register(QueryCache)
class QueryCacheAdmin(admin.ModelAdmin):
    list_display = ['hash_key', 'cached_at', 'expires_at']
    readonly_fields = ['hash_key', 'cached_at', 'result_json']
