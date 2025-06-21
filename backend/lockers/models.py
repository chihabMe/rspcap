# apps/lockers/models.py
from django.db import models
from core.models import BaseModel # Re-using your excellent base model

class LockerStation(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    location_description = models.CharField(max_length=255, help_text="e.g., 'Main entrance, near the west wall'")

    ip_address = models.GenericIPAddressField(unique=True, help_text="The IP address of the KR-BU controller for this station")

    def __str__(self):
        return self.name

class LockerBox(BaseModel):
    class BoxSize(models.TextChoices):
        SMALL = 'SMALL', 'Small'
        MEDIUM = 'MEDIUM', 'Medium'
        LARGE = 'LARGE', 'Large'

    class BoxStatus(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Available'
        OCCUPIED = 'OCCUPIED', 'Occupied'
        MAINTENANCE = 'MAINTENANCE', 'Maintenance'

    station = models.ForeignKey(LockerStation, on_delete=models.CASCADE, related_name='boxes')
    box_number = models.PositiveIntegerField(help_text="The physical box number (e.g., 1-16)")
    size = models.CharField(max_length=10, choices=BoxSize.choices)
    status = models.CharField(max_length=20, choices=BoxStatus.choices, default=BoxStatus.AVAILABLE)

    class Meta:

        unique_together = ('station', 'box_number')

    def __str__(self):
        return f"{self.station.name} - Box {self.box_number} ({self.get_status_display()})"
