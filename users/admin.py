from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("public_id", "first_name", "age", "gender", "language_code", "created_at")
    search_fields = ("public_id", "first_name")
    list_filter = ("gender", "language_code", "created_at")
