from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .utils import create_email_verification_token, send_verification_email

User = get_user_model()


@receiver(post_save, sender=User)
def send_verification_email_on_registration(sender, instance, created, **kwargs):
    """
    Send verification email when a new user is created
    """
    if created and not instance.is_active:
        # Create verification token
        verification_token = create_email_verification_token(instance)
        
        # Send verification email
        try:
            send_verification_email(instance, verification_token)
        except Exception as e:
            # Log the error but don't fail the registration
            print(f"Failed to send verification email to {instance.email}: {str(e)}")
            # In production, use proper logging:
            # import logging
            # logger = logging.getLogger(__name__)
            # logger.error(f"Failed to send verification email to {instance.email}: {str(e)}")


# Make sure to import this in your apps.py
# In users/apps.py:
# from django.apps import AppConfig
# 
# class UsersConfig(AppConfig):
#     default_auto_field = 'django.db.models.BigAutoField'
#     name = 'users'
# 
#     def ready(self):
#         import users.signals
