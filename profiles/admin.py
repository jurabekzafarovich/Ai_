from django.contrib import admin

from .models import PsychologicalProfile


@admin.register(PsychologicalProfile)
class PsychologicalProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "primary_concern", "stress_level", "sleep_quality", "updated_at")
    search_fields = ("user__first_name", "user__public_id", "primary_concern")
