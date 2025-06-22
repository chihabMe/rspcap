import secrets
import string
import logging
from datetime import timedelta
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.template.loader import render_to_string
from django.contrib.sites.models import Site

logger = logging.getLogger(__name__)
DEFAULT_FROM = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com')


def generate_token(length=32):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def get_current_domain():
    # first, try the explicit SITE_DOMAIN
    if getattr(settings, "SITE_DOMAIN", None):
        return settings.SITE_DOMAIN

    # fallback to Sites framework if you ever enable it
    try:
        return Site.objects.get_current().domain
    except:
        return "localhost:8000"


def create_email_verification_token(user):
    from .models import EmailVerificationToken
    EmailVerificationToken.objects.filter(user=user).delete()

    token = generate_token()
    expires_at = timezone.now() + timedelta(hours=24)

    return EmailVerificationToken.objects.create(user=user, token=token, expires_at=expires_at)


def create_password_reset_token(user):
    from .models import PasswordResetToken
    PasswordResetToken.objects.filter(user=user, is_used=False).update(is_used=True)

    token = generate_token()
    expires_at = timezone.now() + timedelta(hours=1)

    return PasswordResetToken.objects.create(user=user, token=token, expires_at=expires_at)


def send_verification_email(user, verification_token):
    domain = get_current_domain()
    url = f"http://{domain}/api/v1/users/verify/?token={verification_token.token}"

    subject = 'Verify your email address'
    message = f"""
    Hi {user.first_name},

    Please click the link below to verify your email:
    {url}

    This link will expire in 24 hours.

    If you didn’t request this, please ignore it.
    """
    html_message = render_to_string('users/emails/verification_email.html', {
        'user': user,
        'verification_url': url,
        'domain': domain,
    })

    try:
        send_mail(subject, message, DEFAULT_FROM, [user.email], html_message=html_message)
    except Exception as e:
        logger.error(f"Failed to send verification email to {user.email}: {e}")


def send_password_reset_email(user, reset_token):
    domain = get_current_domain()
    url = f"http://{domain}/api/v1/users/password/reset/confirm/?token={reset_token.token}"

    subject = 'Password Reset Request'
    message = f"""
    Hi {user.first_name},

    To reset your password, click the link:
    {url}

    This link will expire in 1 hour.
    """
    try:
        html_message = render_to_string('users/emails/password_reset_email.html', {
            'user': user,
            'reset_url': url,
            'domain': domain,
        })
    except Exception as e:
        logger.error(f"Failed to generate the  email template : {e}")
        raise e

    try:
        send_mail(subject, message, DEFAULT_FROM, [user.email], html_message=html_message)
    except Exception as e:
        logger.error(f"Failed to send password reset email to {user.email}: {e}")


def send_welcome_email(user):
    subject = 'Welcome! Your account is now active'
    message = f"""
    Hi {user.first_name},

    Welcome to our platform! Your account is now active.

    You can now log in and use our services.
    """
    try:
        send_mail(subject, message, DEFAULT_FROM, [user.email])
    except Exception as e:
        logger.warning(f"Failed to send welcome email to {user.email}: {e}")


def send_account_deletion_notification(user):
    subject = 'Account Deletion Confirmation'
    message = f"""
    Hi {user.first_name},

    Your account has been deleted.

    If this wasn't you, contact support immediately.
    """
    try:
        send_mail(subject, message, DEFAULT_FROM, [user.email])
    except Exception as e:
        logger.warning(f"Failed to send account deletion email to {user.email}: {e}")
