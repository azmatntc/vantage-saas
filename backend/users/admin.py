from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'org', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'org']
    search_fields = ['email', 'username']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Vantage', {'fields': ('org', 'role', 'avatar_url')}),
    )
