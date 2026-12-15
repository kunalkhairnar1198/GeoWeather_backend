from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView


class SuperuserLoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        try:
            data = super().validate(attrs)
        except AuthenticationFailed:
            # Returns field-level JSON error instead of {"detail": "..."}
            raise serializers.ValidationError({
                "non_field_errors": ["Invalid credentials. Please check your username/email and password."]
            })

        # Optional: Remove these 4 lines if regular users are also allowed to log in
        if not self.user.is_superuser:
            raise serializers.ValidationError({
                "non_field_errors": ["Only superusers are allowed to log in here."]
            })

        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = SuperuserLoginSerializer
