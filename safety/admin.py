from django.contrib import admin

from .models import SafetyAssessment


@admin.register(SafetyAssessment)
class SafetyAssessmentAdmin(admin.ModelAdmin):
    list_display = ("session", "message", "risk_level", "action_required", "created_at")
    list_filter = ("risk_level", "action_required", "created_at")
    search_fields = ("session__public_id", "message__content", "summary")
