import secrets
import string
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from django.template.loader import render_to_string
from django.urls import reverse
from django.contrib.sites.models import Site


def generate_token(length=32):
    """Generate a secure random token"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def create_email_verification_token(user):
    """Create or update email verification token for user"""
    from .models import EmailVerificationToken
    
    # Delete existing token if any
    EmailVerificationToken.objects.filter(user=user).delete()
    
    token = generate_token()
    expires_at = timezone.now() + timedelta(hours=24)  # Token expires in 24 hours
    
    verification_token = EmailVerificationToken.objects.create(
        user=user,
        token=token,
        expires_at=expires_at
    )
    
    return verification_token


def create_password_reset_token(user):
    """Create password reset token for user"""
    from .models import PasswordResetToken
    
    # Mark existing tokens as used
    PasswordResetToken.objects.filter(user=user, is_used=False).update(is_used=True)
    
    token = generate_token()
    expires_at = timezone.now() + timedelta(hours=1)  # Token expires in 1 hour
    
    reset_token = PasswordResetToken.objects.create(
        user=user,
        token=token,
        expires_at=expires_at
    )
    
    return reset_token


def send_verification_email(user, verification_token):
    """Send email verification email to user"""
    try:
        current_site = Site.objects.get_current()
        domain = current_site.domain
    except:
        domain = 'localhost:8000'  # Fallback for development
    
    verification_url = f"http://{domain}/api/v1/auth/verify/?token={verification_token.token}"
    
    subject = 'Verify your email address'
    message = f"""
    Hi {user.first_name},
    
    Please click the link below to verify your email address:
    {verification_url}
    
    This link will expire in 24 hours.
    
    If you didn't create an account, please ignore this email.
    
    Best regards,
    The Team
    """
    
    # You can also use HTML email template
    html_message = render_to_string('users/emails/verification_email.html', {
        'user': user,
        'verification_url': verification_url,
        'domain': domain,
    }) if hasattr(settings, 'TEMPLATES') else None
    
    send_mail(
        subject=subject,
        message=message,
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )


def send_password_reset_email(user, reset_token):
    """Send password reset email to user"""
    try:
        current_site = Site.objects.get_current()
        domain = current_site.domain
    except:
        domain = 'localhost:8000'  # Fallback for development
    
    reset_url = f"http://{domain}/api/v1/auth/password/reset/confirm/?token={reset_token.token}"
    
    subject = 'Password Reset Request'
    message = f"""
    Hi {user.first_name},
    
    You requested a password reset. Click the link below to reset your password:
    {reset_url}
    
    This link will expire in 1 hour.
    
    If you didn't request this reset, please ignore this email.
    
    Best regards,
    The Team
    """
    
    html_message = render_to_string('users/emails/password_reset_email.html', {
        'user': user,
        'reset_url': reset_url,
        'domain': domain,
    }) if hasattr(settings, 'TEMPLATES') else None
    
    send_mail(
        subject=subject,
        message=message,
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )


def send_welcome_email(user):
    """Send welcome email after successful verification"""
    subject = 'Welcome! Your account is now active'
    message = f"""
    Hi {user.first_name},
    
    Welcome to our platform! Your email has been verified and your account is now active.
    
    You can now log in and start using our services.
    
    Best regards,
    The Team
    """
    
    send_mail(
        subject=subject,
        message=message,
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
        recipient_list=[user.email],
        fail_silently=True,  # Don't fail if welcome email fails
    )


def send_account_deletion_notification(user):
    """Send notification email when account is deleted"""
    subject = 'Account Deletion Confirmation'
    message = f"""
    Hi {user.first_name},
    
    Your account has been successfully deleted as requested.
    
    If this was not you, please contact our support team immediately.
    
    Best regards,
    The Team
    """
    
    send_mail(
        subject=subject,
        message=message,
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
        recipient_list=[user.email],
        fail_silently=True,
    )
