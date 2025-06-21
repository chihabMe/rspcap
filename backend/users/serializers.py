# users/serializers.py
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import PasswordResetToken,EmailVerificationToken
from django.core.exceptions import ValidationError
import uuid 

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'}, label="Confirm password")
    registration_choices = [choice for choice in User.UserType.choices if choice[0] != User.UserType.ADMIN]
    user_type = serializers.ChoiceField(choices=registration_choices)
    accepted_terms = serializers.BooleanField(required=True)
    
    class Meta:
        model = User
        fields = ['email', 'password', 'password2', 'user_type', 'phone_number', 'first_name', 'last_name', 'accepted_terms']
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate_password(self, value):
        """Validate password using Django's built-in validators"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate_password2(self, value):
        password = self.initial_data.get('password')
        if password != value:
            raise serializers.ValidationError("Passwords do not match!")
        return value
    
    def validate_accepted_terms(self, value):
        if not value:
            raise serializers.ValidationError("You must accept the terms and conditions to register.")
        return value
    
    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        accepted_terms = validated_data.pop('accepted_terms')
        
        # Create a unique username from the email
        email = validated_data.get('email')
        username = email.split('@')[0] + str(uuid.uuid4())[:4]
        
        user = User(
            username=username,
            is_active=False,  # User must verify email first
            **validated_data
        )
        user.set_password(password)
        user.save()
        
        # Handle terms acceptance
        if accepted_terms:
            user.accept_terms()
        
        return user


class EmailVerificationSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    
    def validate_token(self, value):
        try:
            token_obj = EmailVerificationToken.objects.get(token=value)
            if not token_obj.is_valid():
                raise serializers.ValidationError("Token is invalid or expired.")
            return value
        except EmailVerificationToken.DoesNotExist:
            raise serializers.ValidationError("Invalid token.")


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, style={'input_type': 'password'})
    new_password = serializers.CharField(required=True, style={'input_type': 'password'})
    new_password2 = serializers.CharField(required=True, style={'input_type': 'password'})
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = self.context.get('user')
    
    def validate_old_password(self, value):
        if not self.user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value
    
    def validate_new_password(self, value):
        try:
            validate_password(value, self.user)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError("New passwords do not match.")
        if attrs['old_password'] == attrs['new_password']:
            raise serializers.ValidationError("New password must be different from old password.")
        return attrs
    
    def save(self):
        self.user.set_password(self.validated_data['new_password'])
        self.user.save()
        return self.user


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        try:
            User.objects.get(email=value, is_active=True, is_deleted=False)
            return value
        except User.DoesNotExist:
            # Don't reveal whether email exists or not for security
            return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, style={'input_type': 'password'})
    new_password2 = serializers.CharField(required=True, style={'input_type': 'password'})
    
    def validate_token(self, value):
        try:
            token_obj = PasswordResetToken.objects.get(token=value)
            if not token_obj.is_valid():
                raise serializers.ValidationError("Token is invalid or expired.")
            self.token_obj = token_obj
            return value
        except PasswordResetToken.DoesNotExist:
            raise serializers.ValidationError("Invalid token.")
    
    def validate_new_password(self, value):
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs
    
    def save(self):
        user = self.token_obj.user
        user.set_password(self.validated_data['new_password'])
        user.save()
        
        # Mark token as used
        self.token_obj.is_used = True
        self.token_obj.save()
        
        # Mark all other password reset tokens for this user as used
        PasswordResetToken.objects.filter(
            user=user, 
            is_used=False
        ).update(is_used=True)
        
        return user


class TermsAcceptanceSerializer(serializers.Serializer):
    accepted_terms = serializers.BooleanField(required=True)
    
    def validate_accepted_terms(self, value):
        if not value:
            raise serializers.ValidationError("You must accept the terms and conditions.")
        return value


class AccountDeletionSerializer(serializers.Serializer):
    password = serializers.CharField(required=True, style={'input_type': 'password'})
    confirm_deletion = serializers.BooleanField(required=True)
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
    
    def validate_password(self, value):
        if not self.user.check_password(value):
            raise serializers.ValidationError("Password is incorrect.")
        return value
    
    def validate_confirm_deletion(self, value):
        if not value:
            raise serializers.ValidationError("You must confirm account deletion.")
        return value
    
    def save(self):
        self.user.soft_delete()
        return self.user
