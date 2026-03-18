from django.db import models


class PsychologicalProfile(models.Model):
    user = models.OneToOneField(
        "users.UserProfile",
        on_delete=models.CASCADE,
        related_name="psychological_profile",
    )
    primary_concern = models.CharField(max_length=255, blank=True)
    stress_level = models.PositiveSmallIntegerField(default=0)
    sleep_quality = models.PositiveSmallIntegerField(default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"PsychologicalProfile<{self.user.public_id}>"
