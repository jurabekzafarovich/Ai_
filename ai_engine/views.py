from uuid import UUID

from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from chat.models import ChatMessage, ChatSession
from profiles.models import PsychologicalProfile
from safety.models import SafetyAssessment
from safety.services import analyze_message_risk, build_crisis_response
from users.models import UserProfile

from .services import ask_openai, build_demo_reply


class HealthCheckView(APIView):
    def get(self, request):
        return Response(
            {
                "status": "ok",
                "service": "ai-psychologist-platform",
                "openai_configured": bool(
                    settings.OPENAI_API_KEY
                    and settings.OPENAI_API_KEY != "your_openai_api_key_here"
                ),
            }
        )


class ChatSessionDetailView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, session_id):
        auth_user = self.get_authenticated_user(request)
        if not auth_user:
            return Response(
                {"error": "Avval tizimga kiring."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            UUID(str(session_id))
        except (TypeError, ValueError):
            return Response(
                {"error": "Noto'g'ri session_id format."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session = (
            ChatSession.objects.select_related("user")
            .filter(public_id=session_id)
            .first()
        )
        if not session or session.user.auth_user_id != auth_user.id:
            return Response(
                {"error": "Session topilmadi."},
                status=status.HTTP_404_NOT_FOUND,
            )

        messages = [
            {
                "role": item.role,
                "content": item.content,
                "created_at": item.created_at.isoformat(),
            }
            for item in session.messages.order_by("created_at")
        ]

        return Response(
            {
                "session_id": str(session.public_id),
                "first_name": session.user.first_name,
                "age": session.user.age,
                "gender": session.user.gender,
                "messages": messages,
            }
        )


@method_decorator(csrf_exempt, name="dispatch")
class AIChatView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            auth_user = self.get_authenticated_user(request)
            if not auth_user:
                return Response(
                    {"error": "Avval tizimga kiring."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            message = (request.data.get("message") or "").strip()
            age = request.data.get("age")
            gender = request.data.get("gender")
            first_name = (request.data.get("first_name") or "").strip()
            session_id = request.data.get("session_id")

            if not message:
                return Response(
                    {"error": "`message` maydoni bo'sh bo'lmasligi kerak."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            session = self.get_or_create_session(
                auth_user=auth_user,
                session_id=session_id,
                age=age,
                gender=gender,
                first_name=first_name,
            )
            user_message = ChatMessage.objects.create(
                session=session,
                role="user",
                content=message,
                metadata={"age": age, "gender": gender},
            )
            risk_result = analyze_message_risk(message)
            SafetyAssessment.objects.create(
                session=session,
                message=user_message,
                risk_level=risk_result["risk_level"],
                detected_categories=risk_result["detected_categories"],
                matched_keywords=risk_result["matched_keywords"],
                action_required=risk_result["action_required"],
                summary=risk_result["summary"],
            )

            api_key = settings.OPENAI_API_KEY
            use_openai = bool(api_key and api_key != "your_openai_api_key_here")
            crisis_mode = risk_result["risk_level"] in {"high", "critical"}
            history = self.get_recent_history(session=session, current_message_id=user_message.id)

            if crisis_mode:
                reply = build_crisis_response()
                response_mode = "crisis"
            elif use_openai:
                try:
                    reply = ask_openai(
                        api_key=api_key,
                        model=settings.OPENAI_MODEL,
                        message=message,
                        age=age,
                        gender=gender,
                        history=history,
                    )
                    response_mode = "openai"
                except Exception as exc:
                    reply = build_demo_reply(message=message, age=age, gender=gender, history=history)
                    ChatMessage.objects.create(
                        session=session,
                        role="assistant",
                        content=reply,
                        metadata={
                            "mode": "demo_fallback",
                            "warning": str(exc),
                            "risk_level": risk_result["risk_level"],
                        },
                    )
                    return Response(
                        {
                            "reply": reply,
                            "mode": "demo_fallback",
                            "warning": f"OpenAI chaqiruvida xato: {exc}",
                            "session_id": str(session.public_id),
                            "risk_level": risk_result["risk_level"],
                            "safety_summary": risk_result["summary"],
                        }
                    )
            else:
                reply = build_demo_reply(message=message, age=age, gender=gender, history=history)
                response_mode = "demo"

            ChatMessage.objects.create(
                session=session,
                role="assistant",
                content=reply,
                metadata={
                    "mode": response_mode,
                    "risk_level": risk_result["risk_level"],
                },
            )

            return Response(
                {
                    "reply": reply,
                    "mode": response_mode,
                    "session_id": str(session.public_id),
                    "risk_level": risk_result["risk_level"],
                    "safety_summary": risk_result["summary"],
                }
            )
        except Exception as exc:
            return Response(
                {
                    "error": str(exc),
                    "mode": "server_error",
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def get_or_create_session(self, auth_user, session_id, age=None, gender=None, first_name=""):
        if session_id:
            try:
                UUID(str(session_id))
            except (TypeError, ValueError):
                session_id = None

        if session_id:
            session = (
                ChatSession.objects.select_related("user")
                .filter(public_id=session_id, user__auth_user=auth_user)
                .first()
            )
            if session:
                user = session.user
                self.update_user_profile(user=user, age=age, gender=gender, first_name=first_name)
                return session

        user = UserProfile.objects.filter(auth_user=auth_user).first()
        if not user:
            user = UserProfile.objects.create(
                auth_user=auth_user,
                first_name=first_name or auth_user.first_name,
                age=age or None,
                gender=gender or "",
            )
            PsychologicalProfile.objects.create(user=user)
        else:
            self.update_user_profile(user=user, age=age, gender=gender, first_name=first_name or auth_user.first_name)
            PsychologicalProfile.objects.get_or_create(user=user)
        return ChatSession.objects.create(user=user, title="Yangi suhbat")

    def update_user_profile(self, user, age=None, gender=None, first_name=""):
        changed = False
        if age and user.age != age:
            user.age = age
            changed = True
        if gender and user.gender != gender:
            user.gender = gender
            changed = True
        if first_name and user.first_name != first_name:
            user.first_name = first_name
            changed = True
        if changed:
            user.save(update_fields=["first_name", "age", "gender", "updated_at"])

    def get_recent_history(self, session, current_message_id, limit=6):
        messages = (
            ChatMessage.objects.filter(session=session)
            .exclude(id=current_message_id)
            .order_by("-created_at")[:limit]
        )
        history = []
        for item in reversed(list(messages)):
            history.append(
                {
                    "role": item.role,
                    "content": item.content,
                }
            )
        return history

    def get_authenticated_user(self, request):
        raw_request = getattr(request, "_request", None)
        if not raw_request:
            return None
        user = getattr(raw_request, "user", None)
        if not user or isinstance(user, AnonymousUser) or not user.is_authenticated:
            return None
        return user
