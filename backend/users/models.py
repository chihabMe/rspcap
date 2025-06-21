from django.db import models
from django.contrib.auth.models import AbstractUser
from phonenumber_field.modelfields import PhoneNumberField
from core.models import BaseModel



class User(AbstractUser,BaseModel):
    class UserType(models.TextChoices):
        RESIDENT = 'resident', 'Resident'
        COURIER = 'COURIER', 'Courier'
        ADMIN = 'admin', 'Admin'

    user_type = models.CharField(
        max_length=10,
        choices=UserType.choices,
        default=UserType.RESIDENT,
        help_text="Type of user: Resident, Delivery, or Admin"
    )

    phone_number = PhoneNumberField(
        region="DZ",
        blank=True,
        null=True,
        unique=True,
        help_text="User's phone number. Must be a valid Algerian number (e.g., 05xx, 06xx, 07xx)."
    )

    is_verified = models.BooleanField(
        default=False,
        help_text="True if the user has been verified (e.g., phone or ID)"
    )

    email = models.EmailField(
        unique=True,
        blank=False,
        null=False,
        verbose_name='email address',
        help_text="User's email address. Used for login and notifications."
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

