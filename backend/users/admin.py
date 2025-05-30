from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User # Make sure to import your User model correctly

@admin.register(User)
class UserAdmin(BaseUserAdmin):

    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'phone_number', 'is_verified', 'is_staff')

    list_filter = ('user_type', 'is_verified', 'is_staff', 'is_superuser', 'is_active')

    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone_number')
    
    ordering = ('username',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}), # Standard username/password
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone_number')}),
        ('User Profile', {'fields': ('user_type', 'is_verified')}), # Your custom fields
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    # Layout for
