from django.contrib.auth import get_user_model
from rest_framework import serializers



class UserChoices:  
    RESIDENT = ('resident', 'Resident')
    DELIVERY = ('delivery', 'Delivery')

    CHOICES = [
        RESIDENT,
        DELIVERY,
    ]

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    password2 = serializers.CharField(write_only=True, required=True, label="Confirm password", min_length=8)
    user_type = serializers.ChoiceField(choices=UserChoices.CHOICES)  # Now only RESIDENT & DELIVERY

    class Meta:
        model = User 
        fields = [
            'username',
            'password',
            'password2',
            'email',
            'user_type',
            'phone_number',
        ]
        extra_kwargs = {
            'email': {'required': True},
        }

    def validate_password2(self, value):
        password = self.initial_data.get('password')
        if password != value:
            raise serializers.ValidationError("Passwords do not match!")
        return value

    def create(self, validated_data):
        validated_data.pop("password2")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
