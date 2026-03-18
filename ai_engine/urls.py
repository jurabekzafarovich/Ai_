from django.urls import path

from .views import AIChatView, ChatSessionDetailView, HealthCheckView


urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="ai-health"),
    path("chat/", AIChatView.as_view(), name="ai-chat"),
    path("sessions/<uuid:session_id>/", ChatSessionDetailView.as_view(), name="ai-session-detail"),
]
