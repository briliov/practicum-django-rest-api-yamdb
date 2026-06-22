"""Admin configuration for the User model."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group

from .models import User

admin.site.empty_value_display = '-пусто-'

admin.site.unregister(Group)


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'pk',
        'username',
        'email',
        'role',
        'is_superuser',
    )
    search_fields = ('username', 'email')
    list_filter = ('role',)
