from rest_framework import serializers
from django.contrib.auth import authenticate, get_user_model
from .models import User, Profile
from users.models import Profile
from service.redis_service import RedisService

redis_service = RedisService()
User = get_user_model()

class AdminUserSerializer(serializers.ModelSerializer):
    profile = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "phone",
            "role", "is_active", "date_joined", "last_login", "profile"
        ]

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["address", "country", "dob", "kyc_status", "profile_image"]
        read_only_fields = ["kyc_status"] # cannot change this

class UserDetailedSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer()

    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "phone",
            "role", "is_active", "date_joined", "last_login", "profile"
        ]
        read_only_fields = ["first_name", "last_name", "role", "is_active", "date_joined", "last_login"]

        def update(self, instance, validated_data):
            profile_data = validated_data.pop("profile", {})

            # Update User fields
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()

            # Update profile fields
            profile = instance.Profile
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()
            return instance

class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(required=False)
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "phone", "role", "password", "confirm_password", "profile"]

    def validate(self, data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        profile_data = validated_data.pop("profile", {})
        password = validated_data.pop("password")
        confirm_password = validated_data.pop("confirm_password")
        user = User.objects.create_user(password=password, **validated_data)
        Profile.objects.create(user=user, **profile_data)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        user = authenticate(email=data["email"], password=data["password"])
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")
        data["user"] = user
        return data


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
    confirm_password = serializers.CharField(min_length=8)

    def validate(self, attrs):
        email = attrs.get("email")
        token = attrs.get("token")
        new_password = attrs.get("new_password")
        confirm_password = attrs.get("confirm_password")

        # 1. Check password match
        if new_password != confirm_password:
            raise serializers.ValidationError({"password": "Passwords do not match"})

        # 2. Get token from Redis
        stored_token = redis_service.get(f"reset:{email}")
        if not stored_token:
            raise serializers.ValidationError({"token": "Token expired or not found"})

        # 3. Verify token
        if stored_token != token:
            raise serializers.ValidationError({"token": "Invalid token"})

        return attrs

    def save(self, **kwargs):
        email = self.validated_data.get("email")
        new_password = self.validated_data.get("new_password")
        token = self.validated_data.get("token")

        # 4. Update user password
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "User not found"})

        user.set_password(new_password)
        user.save()

        # 5. Delete token from Redis
        redis_service.delete(f"reset:{email}")
        redis_service.delete(f"token:{token}")

        return user