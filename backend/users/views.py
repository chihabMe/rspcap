from django.contrib.auth import get_user_model
#from django.shortcuts import render
from rest_framework.generics import CreateAPIView


from .serializers import UserRegistrationSerializer


User = get_user_model()

class UserRegistrationView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer


