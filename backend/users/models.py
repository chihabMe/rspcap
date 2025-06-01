from django.db import models
from django.contrib.auth.models import AbstractUser
from core.models import BaseModel



class User(AbstractUser,BaseModel):
    class UserType(models.TextChoices):
        RESIDENT = 'resident', 'Resident'
        DELIVERY = 'delivery', 'Delivery'
        ADMIN = 'admin', 'Admin'

    user_type = models.CharField(
        max_length=10,
        choices=UserType.choices,
        default=UserType.RESIDENT,
        help_text="Type of user: Resident, Courier, or Admin"
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        unique=True,
        help_text="User's phone number, used for contact or login"
    )

    is_verified = models.BooleanField(
        default=False,
        help_text="True if the user has been verified (e.g., phone or ID)"
    )

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

