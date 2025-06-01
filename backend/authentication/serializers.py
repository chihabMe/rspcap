
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.serializers import ModelSerializer

User =  get_user_model()

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    pass

class MeSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ['id','email','username','user_type']
