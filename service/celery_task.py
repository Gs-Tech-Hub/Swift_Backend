from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
import logging
from users.models import User

logger = logging.getLogger(__name__)

@shared_task
def debug_task():
    print("✅ Celery is working!")
    return "Celery OK"

@shared_task(bind=True, max_retries=3, default_retry_delay=30) 
def send_welcome_email(self, email, first_name):
    try:
        subject = "Welcome to SME CROWDFUNDED INVESTMENT"
        message = f"Hi {first_name},\n\nThank you for coming onboard, we are glad to have you here, \n Next step, verify your KYC identity"
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [email]
        
        send_mail(subject, message, from_email, recipient_list)
        logger.info(f"Welcome email sent to {email}")
    except Exception as e:
        logger.error(f"Failed to send welcome email to {email}: {e}")

@shared_task(bind=True, max_retries=3, default_retry_delay=30) 
def send_reset_email(self, email, token):
    try:
        subject = "Password Reset Request"
        message = f"Hi,\n\nClick the link below to reset your password:\n{token}\n\nIf you didn't request this, please ignore this email."
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [email]
        
        send_mail(subject, message, from_email, recipient_list)
        logger.info(f"Password reset email sent to {email}")
    except Exception as e:
        logger.error(f"Failed to send password reset email to {email}: {e}")

@shared_task(bind=True, max_retries=3, default_retry_delay=30) 
def send_password_change_email(self, email):
    try:
        subject = "Your Password Has Been Changed"
        message = "Hi,\n\nThis is a confirmation that the password for your account has just been changed."
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [email]
        
        send_mail(subject, message, from_email, recipient_list)
        logger.info(f"Password change email sent to {email}")
    except Exception as e:
        logger.error(f"Failed to send password change email to {email}: {e}")

