from django.db import models
from django.conf import settings
from djstripe.models import Subscription

class Subscription(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscription"
    )
    djstripe_subscription = models.OneToOneField(
        Subscription,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="app_subscription",
    )

    def __str__(self):
        return f"{self.user.username}'s subscription"
