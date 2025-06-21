
from django.contrib import admin
from .models import LockerStation, LockerBox

@admin.register(LockerStation)
class LockerStationAdmin(admin.ModelAdmin):
    list_display = ('name', 'location_description', 'ip_address')
    search_fields = ('name',)

@admin.register(LockerBox)
class LockerBoxAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'station', 'box_number', 'size', 'status')
    list_filter = ('status', 'size', 'station')
    search_fields = ('station__name',)
