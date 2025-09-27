from django.shortcuts import get_object_or_404
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from rest_framework_simplejwt.tokens import RefreshToken
from .permissions import IsAdminOrDisputeManager



from .models import User
from .serializers import *
from service.celery_task import send_password_change_email, send_welcome_email, send_reset_email
import logging 
from users.permissions import IsAdminOrDisputeManager

logger = logging.getLogger(__name__)

redis_service = RedisService()

User = get_user_model()

redis_service = RedisService()

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # Try to send welcome email, but don't let it crash registration
            try:
                send_welcome_email.delay(user.email, user.first_name)
            except Exception as e:
                # log the error, but don't block registration
                logger.error(f"Failed to queue welcome email: {e}")

            return Response(
                {"message": "User registered successfully"},
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]
            refresh = RefreshToken.for_user(user)
            return Response({
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user":{
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name":user.last_name,
                    "role":user.role,
                    "phone": user.phone,
                }
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        # Pick serializer depending on user role
        if request.user.is_staff or request.user.is_superuser:
            serializer_class = AdminUserSerializer
        else:
            serializer_class = UserDetailedSerializer

        serializer = serializer_class(
            request.user,
            data=request.data,
            partial=True  
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    
class ForgotPasswordView(APIView):
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if serializer.is_valid():   
            email = serializer.validated_data["email"]
            user = User.objects.get(email=email)
            token = redis_service.set_reset_token(email)
            send_reset_email.delay(email, token)
            return Response({"message": "Password reset email sent"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
class ResetPasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            user = serializer.save()
            send_password_change_email(user.email)
            return Response({"message": "Password reset successfully"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

"""ADMIN"""
class AdminUserListView(APIView):
    permission_classes = [IsAdminOrDisputeManager]

    def get(self, request):
        users = User.objects.all().order_by("-date_joined")
        serializer = AdminUserSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminUserDetailView(APIView):
    permission_classes = [IsAdminOrDisputeManager]

    def get(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        serializer = AdminUserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        serializer = AdminUserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        user.is_active = False  # Soft delete by deactivation
        user.save()
        return Response({"message": "User deactivated"}, status=status.HTTP_200_OK)
    
class AdminUserReactivateView(APIView):
    permission_classes = [IsAdminOrDisputeManager]

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user.is_active:
            return Response({"message": "User is already active"}, status=status.HTTP_400_BAD_REQUEST)
        user.is_active = True
        user.save()
        return Response({"message": "User reactivated"}, status=status.HTTP_200_OK)
