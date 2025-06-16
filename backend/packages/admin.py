from django.contrib import admin
from .models import Package

@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Package model.
    """
    list_display = (
        'tracking_number',
        'recipient_name',
        'status',
        'assigned_compartment_display', # Custom method for better display
        'delivered_at',
        'picked_up_at',
        'is_payment_required',
        'payment_status',
        'created_at',
    )
    list_filter = (
        'status',
        'size',
        'is_payment_required',
        'payment_status',
        'delivered_at',
        'picked_up_at',
        'sender_user', # Filter by sender (if registered user)
        'recipient_user', # Filter by recipient (if registered user)
        ('assigned_compartment__station', admin.RelatedOnlyFieldListFilter), # Filter by locker station
    )
    search_fields = (
        'tracking_number',
        'sender_name',
        'recipient_name',
        'recipient_email',
        'recipient_phone_number',
        'delivery_code',
        'pickup_code',
    )
    raw_id_fields = (
        'sender_user',
        'recipient_user',
        'assigned_compartment',
    )
    fieldsets = (
        (None, {
            'fields': ('tracking_number', 'status', 'size') # Add description if you want one in the model
        }),
        ('Sender Details', {
            'fields': ('sender_user', 'sender_name', 'sender_email', 'sender_phone_number'),
            'classes': ('collapse',),
        }),
        ('Recipient Details', {
            'fields': ('recipient_user', 'recipient_name', 'recipient_email', 'recipient_phone_number'),
        }),
        ('Locker Assignment & Codes', {
            'fields': ('assigned_compartment', 'delivery_code', 'pickup_code', 'qr_code_data'),
        }),
        ('Payment Information', {
            'fields': ('is_payment_required', 'payment_amount', 'payment_status'),
            'classes': ('collapse',),
        }),
        ('Timestamps & Attempts', {
            'fields': ('delivered_at', 'picked_up_at', 'expected_pickup_by', 'delivery_attempt_count', 'pickup_attempt_count', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = (
        'created_at',
        'updated_at',
        'delivered_at',
        'picked_up_at',
        'payment_status', # Payment status might be updated by a separate payment integration
        'delivery_attempt_count',
        'pickup_attempt_count',
    )

    # Custom method to display assigned compartment details
    def assigned_compartment_display(self, obj):
        if obj.assigned_compartment:
            return f"{obj.assigned_compartment.station.station_id} - Compartment {obj.assigned_compartment.compartment_number}"
        return "N/A"
    assigned_compartment_display.short_description = "Assigned Compartment" # Column header