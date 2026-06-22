"""Admin configuration for the User model."""
from django.contrib import admin

from .models import User

admin.site.empty_value_display = '-пусто-'


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Admin panel for the User model."""

    list_display = (
        'pk', 'username', 'email', 'role', 'is_superuser'
    )
    search_fields = ('username', 'email')
    list_filter = ('role',)
