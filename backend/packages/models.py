from django.db import models
from core.models import BaseModel # Assuming BaseModel provides created_at, updated_at
from phonenumber_field.modelfields import PhoneNumberField


class Package(BaseModel):
    """
    Represents a package being processed by the locker system.
    """
    STATUS_CHOICES = [
        ('pending_delivery', 'Pending Delivery'),
        ('in_locker', 'In Locker'),
        ('picked_up', 'Picked Up'),
        ('expired', 'Expired (Not Picked Up)'),
        ('returned', 'Returned to Sender'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('not_required', 'Not Required'),
        ('pending', 'Pending Payment'),
        ('paid', 'Paid'),
        ('refunded', 'Refunded'),
    ]

    SIZE_CHOICES = [ # Should align with LockerCompartment sizes
        ('small', 'Small'),
        ('medium', 'Medium'),
        ('large', 'Large'),
        ('extra_large', 'Extra Large'),
    ]

    tracking_number = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique tracking number for the package, usually from the courier."
    )

    # Sender information (can be a registered user or just details)
    sender_user = models.ForeignKey(
        'users.User', # String reference to the User model in the 'users' app
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_packages',
        help_text="The registered user who sent/registered the package (if applicable)."
    )
    sender_name = models.CharField(
        max_length=255,
        help_text="Full name of the package sender."
    )
    sender_email = models.EmailField(
        blank=True,
        null=True,
        help_text="Email of the package sender."
    )
    sender_phone_number = PhoneNumberField(
        region="DZ",
        blank=True,
        null=True,
        help_text="Phone number of the package sender."
    )

    # Recipient information
    recipient_user = models.ForeignKey(
        'users.User', # String reference to the User model in the 'users' app
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_packages',
        help_text="The registered user who is the intended recipient (if applicable)."
    )
    recipient_name = models.CharField(
        max_length=255,
        help_text="Full name of the package recipient."
    )
    recipient_email = models.EmailField(
        help_text="Email of the package recipient, used for notifications."
    )
    recipient_phone_number = PhoneNumberField(
        region="DZ",
        help_text="Phone number of the package recipient, used for notifications."
    )

    delivery_code = models.CharField(
        max_length=50,
        unique=True, # Each delivery code should be unique
        help_text="Code provided to the courier to place the package in the locker."
    )
    pickup_code = models.CharField(
        max_length=50,
        unique=True, # Each pickup code should be unique
        help_text="Code provided to the recipient to pick up the package from the locker."
    )
    qr_code_data = models.TextField(
        null=True,
        blank=True,
        help_text="Data encoded in the QR code for pickup (e.g., a URL or unique ID)."
    )

    size = models.CharField(
        max_length=20,
        choices=SIZE_CHOICES,
        default='medium',
        help_text="Required size of the locker compartment for this package."
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending_delivery',
        help_text="Current status of the package."
    )

    # Link to the locker compartment where the package is/will be stored
    assigned_compartment = models.OneToOneField(
        'lockers.LockerCompartment', # String reference to LockerCompartment in 'lockers' app
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_package_in_compartment', # Matches the current_package field in LockerCompartment
        help_text="The locker compartment currently assigned to or holding this package."
    )

    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp when the package was successfully placed in a locker by courier."
    )
    picked_up_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp when the package was successfully picked up by the recipient."
    )
    expected_pickup_by = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp by which the package should be picked up before expiring."
    )

    delivery_attempt_count = models.IntegerField(
        default=0,
        help_text="Number of delivery attempts made for this package."
    )
    pickup_attempt_count = models.IntegerField(
        default=0,
        help_text="Number of pickup attempts made for this package."
    )

    is_payment_required = models.BooleanField(
        default=False,
        help_text="Indicates if payment is required from the recipient to pick up the package."
    )
    payment_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="The amount required for pickup, if payment is required."
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='not_required',
        help_text="Current payment status for the package (if payment is required)."
    )

    class Meta:
        verbose_name = 'Package'
        verbose_name_plural = 'Packages'
        ordering = ['-created_at'] # Order by most recently created

    def __str__(self):
        return f"Package {self.tracking_number} - Recipient: {self.recipient_name} - Status: {self.status}"