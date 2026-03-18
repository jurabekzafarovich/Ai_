from django.db import models


class SafetyAssessment(models.Model):
    RISK_LEVEL_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

    session = models.ForeignKey(
        "chat.ChatSession",
        on_delete=models.CASCADE,
        related_name="safety_assessments",
    )
    message = models.ForeignKey(
        "chat.ChatMessage",
        on_delete=models.CASCADE,
        related_name="safety_assessments",
    )
    risk_level = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES, default="low")
    detected_categories = models.JSONField(default=list, blank=True)
    matched_keywords = models.JSONField(default=list, blank=True)
    action_required = models.BooleanField(default=False)
    summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"SafetyAssessment<{self.risk_level}>"
