# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from .models import EmailVerificationToken, PasswordResetToken
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe

User = get_user_model()


class CustomUserAdmin(BaseUserAdmin):
    # Display fields in the admin list view
    list_display = (
        'email', 'username', 'first_name', 'last_name', 
        'user_type', 'is_active', 'is_verified', 'accepted_terms',
        'is_deleted', 'date_joined', 'last_login'
    )
    
    # Filters in the admin list view
    list_filter = (
        'user_type', 'is_active', 'is_verified', 'accepted_terms',
        'is_deleted', 'is_staff', 'is_superuser', 'date_joined'
    )
    
    # Search fields
    search_fields = ('email', 'username', 'first_name', 'last_name', 'phone_number')
    
    # Ordering
    ordering = ('-date_joined',)
    
    # Fields to display in the user detail view
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone_number')}),
        ('User Type & Verification', {
            'fields': ('user_type', 'is_verified')
        }),
        ('Terms & Conditions', {
            'fields': ('accepted_terms', 'terms_accepted_at'),
            'classes': ('collapse',)
        }),
        ('Account Status', {
            'fields': ('is_active', 'is_staff', 'is_superuser')
        }),
        ('Deletion Status', {
            'fields': ('is_deleted', 'deleted_at'),
            'classes': ('collapse',)
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
        ('Groups & Permissions', {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
    )
    
    # Fields to display when adding a new user
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
        ('Personal Info', {
            'fields': ('first_name', 'last_name', 'phone_number')
        }),
        ('User Type', {
            'fields': ('user_type',)
        }),
    )
    
    # Read-only fields
    readonly_fields = ('date_joined', 'last_login', 'terms_accepted_at', 'deleted_at')
    
    # Actions
    actions = ['activate_users', 'deactivate_users', 'soft_delete_users', 'restore_users', 'hard_delete_users']
    
    def get_queryset(self, request):
        # Show all users including soft-deleted ones in admin
        return User.all_objects.all()
    
    def activate_users(self, request, queryset):
        """Activate selected users"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} users were successfully activated.')
    activate_users.short_description = "Activate selected users"
    
    def deactivate_users(self, request, queryset):
        """Deactivate selected users"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} users were successfully deactivated.')
    deactivate_users.short_description = "Deactivate selected users"
    
    def soft_delete_users(self, request, queryset):
        """Soft delete selected users"""
        count = 0
        for user in queryset:
            if not user.is_deleted:
                user.soft_delete()
                count += 1
        self.message_user(request, f'{count} users were successfully soft deleted.')
    soft_delete_users.short_description = "Soft delete selected users"
    
    def restore_users(self, request, queryset):
        """Restore soft deleted users"""
        count = 0
        for user in queryset:
            if user.is_deleted:
                user.restore()
                count += 1
        self.message_user(request, f'{count} users were successfully restored.')
    restore_users.short_description = "Restore soft deleted users"
    
    def hard_delete_users(self, request, queryset):
        """Permanently delete selected users (admin only)"""
        if not request.user.is_superuser:
            self.message_user(request, "Only superusers can permanently delete users.", level='ERROR')
            return
        
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'{count} users were permanently deleted.')
    hard_delete_users.short_description = "⚠️ PERMANENTLY delete selected users"
    
    # Custom display methods
    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()
    get_full_name.short_description = 'Full Name'
    
    # Color coding for different statuses
    def colored_status(self, obj):
        if obj.is_deleted:
            color = 'red'
            status = 'Deleted'
        elif not obj.is_active:
            color = 'orange'
            status = 'Inactive'
        elif not obj.accepted_terms:
            color = 'blue'
            status = 'Pending Terms'
        else:
            color = 'green'
            status = 'Active'
        
        return format_html(
            '<span style="color: {};">{}</span>',
            color,
            status
        )
    colored_status.short_description = 'Status'


@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'token_preview', 'created_at', 'expires_at', 'is_used', 'is_expired_display')
    list_filter = ('is_used', 'created_at', 'expires_at')
    search_fields = ('user__email', 'user__username', 'token')
    readonly_fields = ('token', 'created_at', 'expires_at', 'is_expired_display')
    
    def token_preview(self, obj):
        return f"{obj.token[:10]}..." if obj.token else ""
    token_preview.short_description = 'Token Preview'
    
    def is_expired_display(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expired</span>')
        return format_html('<span style="color: green;">Valid</span>')
    is_expired_display.short_description = 'Status'


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'token_preview', 'created_at', 'expires_at', 'is_used', 'is_expired_display')
    list_filter = ('is_used', 'created_at', 'expires_at')
    search_fields = ('user__email', 'user__username', 'token')
    readonly_fields = ('token', 'created_at', 'expires_at', 'is_expired_display')
    
    def token_preview(self, obj):
        return f"{obj.token[:10]}..." if obj.token else ""
    token_preview.short_description = 'Token Preview'
    
    def is_expired_display(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expired</span>')
        return format_html('<span style="color: green;">Valid</span>')
    is_expired_display.short_description = 'Status'


# Register the User model with the custom admin
admin.site.register(User, CustomUserAdmin)

# Customize admin site headers
admin.site.site_header = "User Management Admin"
admin.site.site_title = "User Admin Portal"
admin.site.index_title = "Welcome to User Management Portal"
