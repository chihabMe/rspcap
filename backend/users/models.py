# users/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from phonenumber_field.modelfields import PhoneNumberField

from django.contrib.auth.models import BaseUserManager
from core.models import BaseModel
from django.utils import timezone


class UserManager(BaseUserManager):

    
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)
    
    def all_with_deleted(self):
        """Include soft-deleted users"""
        return super().get_queryset()
    
    def deleted_only(self):
        """Get only soft-deleted users"""
        return super().get_queryset().filter(is_deleted=True)


class User(AbstractUser, BaseModel):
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
    
    # New fields for the requested features
    accepted_terms = models.BooleanField(
        default=False,
        help_text="True if user has accepted terms and conditions"
    )
    terms_accepted_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp when user accepted terms"
    )
    is_deleted = models.BooleanField(
        default=False,
        help_text="Soft delete flag"
    )
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp when user was soft deleted"
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    # Use custom manager
    objects = UserManager()
    all_objects = models.Manager()  # Access to all users including deleted
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"
    
    def soft_delete(self):
        """Soft delete the user"""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.is_active = False  # Also deactivate
        self.save()
    
    def restore(self):
        """Restore soft deleted user"""
        self.is_deleted = False
        self.deleted_at = None
        self.is_active = True
        self.save()
    
    def accept_terms(self):
        """Mark terms as accepted"""
        self.accepted_terms = True
        self.terms_accepted_at = timezone.now()
        self.save()


class EmailVerificationToken(models.Model):
    """Model to store email verification tokens"""
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        related_name='email_verification_token'
    )
    token = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Email Verification Token'
        verbose_name_plural = 'Email Verification Tokens'
    
    def is_expired(self):
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        return not self.is_used and not self.is_expired()


class PasswordResetToken(models.Model):
    """Model to store password reset tokens"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='password_reset_tokens'
    )
    token = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Password Reset Token'
        verbose_name_plural = 'Password Reset Tokens'
    
    def is_expired(self):
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        return not self.is_used and not self.is_expired()
