from django.contrib import admin
from .models import Parcel, ParcelActivity

class ParcelActivityInline(admin.TabularInline):
    """Allows viewing activities directly within the Parcel admin page."""
    model = ParcelActivity
    extra = 0
    readonly_fields = ('activity_type', 'notes', 'created_at')
    can_delete = False

@admin.register(Parcel)
class ParcelAdmin(admin.ModelAdmin):
    list_display = (
        'tracking_number', 'status', 'locker_box', 'courier', 
        'recipient_phone', 'created_at', 'collected_at'
    )
    list_filter = ('status', 'locker_box__station')
    search_fields = ('tracking_number', 'recipient_phone', 'pickup_code')
    readonly_fields = ('pickup_code', 'created_at', 'updated_at', 'collected_at')
    inlines = [ParcelActivityInline]

@admin.register(ParcelActivity)
class ParcelActivityAdmin(admin.ModelAdmin):
    list_display = ('parcel', 'activity_type', 'created_at')
    list_filter = ('activity_type',)
    search_fields = ('parcel__tracking_number',)

# Register your models here.
