from django.contrib import admin
from .models import ChatMessage


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "user_message", "bot_message")
    search_fields = ("user_message", "bot_message")
    ordering = ("-created_at",)