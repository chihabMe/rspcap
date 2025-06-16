from django.contrib import admin
from .models import LockerStation, HardwareDevice, LockerCompartment

# Register your models here.

@admin.register(LockerStation)
class LockerStationAdmin(admin.ModelAdmin):
    """
    Admin configuration for the LockerStation model.
    """
    list_display = (
        'name',
        'station_id',
        'status',
        'total_compartments',
        'created_at',
        'updated_at'
    )
    list_filter = ('status',)
    search_fields = ('name', 'station_id', 'address')
    # Use fieldsets for better organization of fields in the detail view
    fieldsets = (
        (None, {
            'fields': ('name', 'station_id', 'status', 'description', 'total_compartments')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',), # Make timestamps collapsible
        }),
    )
    readonly_fields = ('created_at', 'updated_at') # Make timestamps read-only


@admin.register(HardwareDevice)
class HardwareDeviceAdmin(admin.ModelAdmin):
    """
    Admin configuration for the HardwareDevice model.
    """
    list_display = (
        'name',
        'device_type',
        'serial_number',
        'station',
        'ip_address',
        'status',
        'last_heartbeat',
    )
    list_filter = ('device_type', 'status', 'station')
    search_fields = ('name', 'serial_number', 'ip_address')
    raw_id_fields = ('station', 'parent_device',) # Use raw_id_fields for FKs to improve admin performance with many related objects
    fieldsets = (
        (None, {
            'fields': ('name', 'device_type', 'serial_number', 'status', 'firmware_version')
        }),
        ('Location & Network', {
            'fields': ('station', 'parent_device', 'ip_address', 'port', 'rs485_address'),
        }),
        ('Monitoring', {
            'fields': ('last_heartbeat',),
            'classes': ('collapse',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ('created_at', 'updated_at', 'last_heartbeat')


@admin.register(LockerCompartment)
class LockerCompartmentAdmin(admin.ModelAdmin):
    """
    Admin configuration for the LockerCompartment model.
    """
    list_display = (
        'compartment_display', # Custom method for display
        'station',
        'size',
        'status',
        'lock_status',
        'is_light_on',
        'cu_device',
        'lock_address_on_cu',
        'current_package', # Will show the package object once 'packages' app is ready
    )
    list_filter = ('station', 'size', 'status', 'lock_status', 'is_light_on')
    search_fields = ('station__name', 'station__station_id', 'compartment_number')
    raw_id_fields = ('station', 'cu_device', 'current_package',) # Use raw_id_fields for FKs
    fieldsets = (
        (None, {
            'fields': ('station', 'compartment_number', 'size', 'status', 'lock_status', 'is_light_on')
        }),
        ('Hardware Connection', {
            'fields': ('cu_device', 'lock_address_on_cu'),
        }),
        ('Current Occupancy', {
            'fields': ('current_package',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    readonly_fields = ('created_at', 'updated_at', 'current_package')

    # Custom method to display compartment number and station name together
    def compartment_display(self, obj):
        return f"{obj.station.name} - {obj.compartment_number}"
    compartment_display.short_description = "Compartment" # Column header in admin list