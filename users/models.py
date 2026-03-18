import uuid

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    GENDER_CHOICES = [
        ("erkak", "Erkak"),
        ("ayol", "Ayol"),
    ]

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    auth_user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="ai_profile",
        null=True,
        blank=True,
    )
    first_name = models.CharField(max_length=120, blank=True)
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True)
    language_code = models.CharField(max_length=10, default="uz")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        name = self.first_name or (self.auth_user.username if self.auth_user else "Anonim")
        return f"{name} ({self.public_id})"
