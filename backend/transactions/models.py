from django.db import models
from core.models import BaseModel
# Import models from other apps using their full path to avoid circular imports
# or issues if apps are not fully loaded during initial setup.
from django.conf import settings # To get the AUTH_USER_MODEL
# from users.models import User # Alternative: direct import if no circular dependency issues arise
# from packages.models import Package # Alternative: direct import
# from lockers.models import LockerCompartment # Alternative: direct import


class DeliveryEvent(BaseModel):
    """
    Records an event when a package is successfully delivered into a locker compartment.
    """
    DELIVERY_METHOD_CHOICES = [
        ('courier_app', 'Courier App'),
        ('manual_override', 'Manual Override'), # e.g., admin places package
    ]
    DELIVERY_STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('pending', 'Pending Confirmation'), # For future advanced flows
    ]

    package = models.OneToOneField( # One-to-one as one delivery event per package
        'packages.Package',
        on_delete=models.CASCADE, # If package is deleted, delivery event is also deleted
        related_name='delivery_event',
        help_text="The package that was delivered."
    )
    courier = models.ForeignKey(
        settings.AUTH_USER_MODEL, # Uses the custom User model
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deliveries_made',
        help_text="The courier who performed the delivery."
    )
    locker_compartment = models.ForeignKey(
        'lockers.LockerCompartment',
        on_delete=models.SET_NULL, # Keep record of delivery even if compartment is removed
        null=True,
        blank=True,
        related_name='deliveries_to_compartment',
        help_text="The compartment where the package was placed."
    )
    locker_station = models.ForeignKey(
        'lockers.LockerStation',
        on_delete=models.SET_NULL, # Keep record of delivery even if station is removed
        null=True,
        blank=True,
        related_name='deliveries_to_station',
        help_text="The locker station where the delivery occurred."
    )
    delivery_method = models.CharField(
        max_length=50,
        choices=DELIVERY_METHOD_CHOICES,
        default='courier_app',
        help_text="Method used for delivery (e.g., courier app, manual override)."
    )
    status = models.CharField(
        max_length=20,
        choices=DELIVERY_STATUS_CHOICES,
        default='success',
        help_text="Status of the delivery attempt (success, failed, etc.)."
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Any additional notes about the delivery."
    )

    class Meta:
        verbose_name = 'Delivery Event'
        verbose_name_plural = 'Delivery Events'
        ordering = ['-created_at']

    def __str__(self):
        return f"Delivery of {self.package.tracking_number} by {self.courier.email if self.courier else 'N/A'} at {self.locker_station.station_id if self.locker_station else 'N/A'} on {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class PickupEvent(BaseModel):
    """
    Records an event when a package is successfully picked up from a locker compartment.
    """
    PICKUP_METHOD_CHOICES = [
        ('qr_code', 'QR Code Scan'),
        ('pickup_code', 'Pickup Code Entry'),
        ('face_recognition', 'Face Recognition'), # As per user manual, could be a future feature
        ('manual_override', 'Manual Override'), # e.g., admin retrieves package
    ]
    PICKUP_STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('pending', 'Pending Confirmation'),
    ]

    package = models.OneToOneField( # One-to-one as one pickup event per package
        'packages.Package',
        on_delete=models.CASCADE,
        related_name='pickup_event',
        help_text="The package that was picked up."
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pickups_made',
        help_text="The recipient who performed the pickup (can be the registered recipient user or someone else)."
    )
    locker_compartment = models.ForeignKey(
        'lockers.LockerCompartment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="The compartment from which the package was retrieved."
    )
    locker_station = models.ForeignKey(
        'lockers.LockerStation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="The locker station where the pickup occurred."
    )
    pickup_method = models.CharField(
        max_length=50,
        choices=PICKUP_METHOD_CHOICES,
        default='pickup_code',
        help_text="Method used for pickup (e.g., QR code, pickup code)."
    )
    status = models.CharField(
        max_length=20,
        choices=PICKUP_STATUS_CHOICES,
        default='success',
        help_text="Status of the pickup attempt (success, failed, etc.)."
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Any additional notes about the pickup."
    )

    class Meta:
        verbose_name = 'Pickup Event'
        verbose_name_plural = 'Pickup Events'
        ordering = ['-created_at']

    def __str__(self):
        return f"Pickup of {self.package.tracking_number} by {self.recipient.email if self.recipient else 'N/A'} from {self.locker_station.station_id if self.locker_station else 'N/A'} on {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class PaymentTransaction(BaseModel):
    """
    Records a payment transaction related to a package or locker service.
    Relevant given the ICT104U (Bill Acceptor) mentioned in documentation.
    """
    TRANSACTION_TYPE_CHOICES = [
        ('pickup_fee', 'Pickup Fee'),
        ('overdue_fee', 'Overdue Fee'),
        ('locker_rental', 'Locker Rental'),
        # Add other types as needed
    ]
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash (Bill Acceptor)'), # Direct link to ICT104U
        ('credit_card', 'Credit Card (POS)'),
        ('mobile_payment', 'Mobile Payment (e.g., QR Pay)'),
        ('other', 'Other'),
    ]
    TRANSACTION_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    package = models.ForeignKey(
        'packages.Package',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payment_transactions',
        help_text="The package associated with this payment transaction (if any)."
    )
    payer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments_made',
        help_text="The user who made the payment."
    )
    transaction_type = models.CharField(
        max_length=50,
        choices=TRANSACTION_TYPE_CHOICES,
        help_text="Type of payment transaction."
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Amount of the transaction."
    )
    payment_method = models.CharField(
        max_length=50,
        choices=PAYMENT_METHOD_CHOICES,
        help_text="Method used for payment."
    )
    status = models.CharField(
        max_length=20,
        choices=TRANSACTION_STATUS_CHOICES,
        default='pending',
        help_text="Current status of the transaction."
    )
    transaction_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        help_text="Unique ID from payment gateway or hardware device for this transaction."
    )
    hardware_device = models.ForeignKey(
        'lockers.HardwareDevice',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'device_type': 'BILL_ACCEPTOR'},
        related_name='payment_device_transactions',
        help_text="The hardware device (e.g., bill acceptor) involved in the transaction."
    )
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Any additional notes about the transaction."
    )

    class Meta:
        verbose_name = 'Payment Transaction'
        verbose_name_plural = 'Payment Transactions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_type} - {self.amount} ({self.status}) on {self.created_at.strftime('%Y-%m-%d %H:%M')}"