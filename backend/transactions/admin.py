from django.contrib import admin
from .models import DeliveryEvent, PickupEvent, PaymentTransaction

@admin.register(DeliveryEvent)
class DeliveryEventAdmin(admin.ModelAdmin):
    list_display = ('package', 'courier', 'locker_station', 'delivery_method', 'status', 'created_at')
    list_filter = ('status', 'delivery_method', 'locker_station', 'created_at')
    search_fields = ('package__tracking_number', 'courier__email', 'locker_station__station_id')
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('package', 'courier', 'locker_compartment', 'locker_station')
    fieldsets = (
        (None, {
            'fields': ('package', 'status', 'delivery_method')
        }),
        ('Location Details', {
            'fields': ('locker_station', 'locker_compartment')
        }),
        ('Actor Details', {
            'fields': ('courier',)
        }),
        ('Additional Information', {
            'fields': ('notes',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(PickupEvent)
class PickupEventAdmin(admin.ModelAdmin):
    list_display = ('package', 'recipient', 'locker_station', 'pickup_method', 'status', 'created_at')
    list_filter = ('status', 'pickup_method', 'locker_station', 'created_at')
    search_fields = ('package__tracking_number', 'recipient__email', 'locker_station__station_id')
    readonly_fields = ('created_at', 'updated_at')
    autocomplete_fields = ('package', 'recipient', 'locker_compartment', 'locker_station')
    fieldsets = (
        (None, {
            'fields': ('package', 'status', 'pickup_method')
        }),
        ('Location Details', {
            'fields': ('locker_station', 'locker_compartment')
        }),
        ('Actor Details', {
            'fields': ('recipient',)
        }),
        ('Additional Information', {
            'fields': ('notes',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'package', 'payer', 'transaction_type', 'amount', 'payment_method', 'status', 'created_at')
    list_filter = ('status', 'transaction_type', 'payment_method', 'created_at')
    search_fields = ('transaction_id', 'package__tracking_number', 'payer__email')
    readonly_fields = ('created_at', 'updated_at', 'transaction_id')
    autocomplete_fields = ('package', 'payer', 'hardware_device')
    fieldsets = (
        (None, {
            'fields': ('transaction_id', 'package', 'status', 'transaction_type', 'payment_method')
        }),
        ('Financial Details', {
            'fields': ('amount',)
        }),
        ('Actor and Device', {
            'fields': ('payer', 'hardware_device')
        }),
        ('Additional Information', {
            'fields': ('notes',),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
