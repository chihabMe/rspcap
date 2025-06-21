from django.contrib.auth import get_user_model
from rest_framework import serializers
import uuid 

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'}, label="Confirm password")


    registration_choices = [choice for choice in User.UserType.choices if choice[0] != User.UserType.ADMIN]
    user_type = serializers.ChoiceField(choices=registration_choices)

    class Meta:
        model = User
        fields = ['email', 'password', 'password2', 'user_type', 'phone_number', 'first_name', 'last_name']
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }

    def validate_password2(self, value):
        password = self.initial_data.get('password')
        if password != value:

            raise serializers.ValidationError("Passwords do not match!")

        return value 

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')

        # --- IMPROVEMENT: Handle username automatically ---
        # Create a unique username from the email or a random value
        email = validated_data.get('email')
        username = email.split('@')[0] + str(uuid.uuid4())[:4] # e.g., 'user' + 'a1b2'

        user = User(
            username=username,
            **validated_data
        )
        user.set_password(password)
        user.save()
        return user
