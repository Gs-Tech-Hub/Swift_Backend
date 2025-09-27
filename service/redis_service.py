import redis
from django.conf import settings

import secrets
import string

def generate_otp(length=6):
    digits = string.digits 
    return ''.join(secrets.choice(digits) for _ in range(length))


class RedisService:
    def __init__(self):
        self.client = redis.StrictRedis.from_url(
            getattr(settings, "REDIS_URL", "redis://localhost:6379/0"),
            decode_responses=True
        )

    def set(self, key, value, ex=None):
        """Set a value in Redis with an optional expiration time."""
        self.client.set(name=key, value=value, ex=ex)

    def get(self, key):
        """Get a value from Redis."""
        return self.client.get(name=key)

    def delete(self, key):
        """Delete a key from Redis."""
        self.client.delete(key)

    
    def set_reset_token(self, email, token=None, expiration=600):
        """Set a password reset token for a user with an expiration time of 10 minutes."""
        if token is None:
            token = generate_otp(4)
        self.client.set(f"reset:{email}", token, ex=expiration)
        self.client.set(f"token:{token}", email, ex=expiration)
        return token

    def get_email_by_token(self, token):
        """Get the email associated with a reset token."""
        return self.client.get(f"token:{token}")