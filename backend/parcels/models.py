
import uuid
from django.db import models
from django.conf import settings
from lockers.models import LockerBox
from core.models import BaseModel # Assuming you have this from your other apps

def generate_pickup_code():
    """Generates a random, 6-character uppercase alphanumeric code."""
    return str(uuid.uuid4().hex[:6]).upper()

class Parcel(BaseModel):
    """Represents a single package in the locker system."""
    class ParcelStatus(models.TextChoices):
        READY_FOR_PICKUP = 'READY_FOR_PICKUP', 'Ready for Pickup'
        COLLECTED = 'COLLECTED', 'Collected'
        EXPIRED = 'EXPIRED', 'Expired'

    tracking_number = models.CharField(max_length=100, unique=True, db_index=True)
    courier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='parcels_dropped_off'
    )
    recipient_phone = models.CharField(max_length=20, help_text="Recipient's phone number for notifications")
    locker_box = models.OneToOneField(
        LockerBox,
        on_delete=models.PROTECT,
        related_name='parcel'
    )
    pickup_code = models.CharField(
        max_length=6,
        default=generate_pickup_code,
        unique=True,
        db_index=True
    )
    status = models.CharField(
        max_length=20,
        choices=ParcelStatus.choices,
        default=ParcelStatus.READY_FOR_PICKUP
    )
    collected_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Parcel {self.tracking_number} in Box {self.locker_box.box_number}"

class ParcelActivity(BaseModel):
    """Logs the history of events for a parcel."""
    class ActivityType(models.TextChoices):
        DROPPED_OFF = 'DROPPED_OFF', 'Dropped Off'
        NOTIFICATION_SENT = 'NOTIFICATION_SENT', 'Notification Sent'
        COLLECTED = 'COLLECTED', 'Collected'
        REMINDER_SENT = 'REMINDER_SENT', 'Reminder Sent'

    parcel = models.ForeignKey(Parcel, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=ActivityType.choices)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Parcel Activities"

    def __str__(self):
        return f"{self.parcel.tracking_number} - {self.get_activity_type_display()}"
