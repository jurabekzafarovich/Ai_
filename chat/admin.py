from django.contrib import admin

from .models import ChatMessage, ChatSession


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ("role", "content", "metadata", "created_at")


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ("public_id", "user", "title", "is_active", "updated_at")
    search_fields = ("public_id", "user__first_name", "user__public_id", "title")
    list_filter = ("is_active", "created_at", "updated_at")
    inlines = [ChatMessageInline]


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("session", "role", "short_content", "created_at")
    search_fields = ("session__public_id", "content")
    list_filter = ("role", "created_at")

    def short_content(self, obj):
        return obj.content[:80]

    short_content.short_description = "Content"
