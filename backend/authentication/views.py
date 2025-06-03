from os import sched_rr_get_interval
from django.shortcuts import render
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
from rest_framework.permissions import AllowAny 
from rest_framework.generics import RetrieveAPIView

from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.views import TokenObtainPairView , TokenRefreshView as BaseTokenRefreshView
from .serializers import MyTokenObtainPairSerializer,MeSerializer

from rest_framework_simplejwt.exceptions import TokenError, InvalidToken


# Create your views here.

class LoginView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

        access_token = serializer.validated_data.get("access")
        refresh_token = serializer.validated_data.get("refresh")

        response = Response(serializer.validated_data, status=status.HTTP_200_OK)

        # Set access token cookie
        response.set_cookie(
            key=settings.SIMPLE_JWT['AUTH_COOKIE'],
            value=access_token,
            expires=settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'],
            secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
            httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
            samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE'],
            path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'],
            domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN'],
        )

        # Set refresh token cookie (if you're using refresh tokens and want it in a cookie)
        if refresh_token:
            response.set_cookie(
                key=settings.SIMPLE_JWT['AUTH_COOKIE_REFRESH'],
                value=refresh_token,
                expires=settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'],
                secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
                httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
                samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE'],
                path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'], # Consider a more specific path for refresh, e.g., '/api/token/refresh/'
                domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN'],
            )
        return response

class MeView(RetrieveAPIView):
    serializer_class = MeSerializer
    def get_object(self):
        return self.request.user


class RefreshTokenView(BaseTokenRefreshView):
    permission_classes = [AllowAny]

    def get_refresh_token_from_request(self, request):
        cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH')
        if not cookie_name:
            return None, "Missing AUTH_COOKIE_REFRESH in SIMPLE_JWT settings."

        # First try from HttpOnly cookie
        token = request.COOKIES.get(cookie_name)
        if token:
            return token, None

        # Fallback: try from request body (optional)
        token = request.data.get("refresh")
        if token:
            return token, None

        return None, f"Refresh token not found in cookie ('{cookie_name}') or request body."

    def set_cookie(self, response, key, value, expires):
        """Centralized cookie setting logic."""
        response.set_cookie(
            key=key,
            value=value,
            expires=expires,
            secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
            httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
            samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE'],
            path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'],
            domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN']
        )

    def post(self, request, *args, **kwargs):
        # Get refresh token
        refresh_token, error = self.get_refresh_token_from_request(request)
        if error:
            return Response({"detail": error}, status=status.HTTP_401_UNAUTHORIZED)

        serializer = self.get_serializer(data={"refresh": refresh_token})


        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0])
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        response = Response(data, status=status.HTTP_200_OK)

        # Set new access token in cookie
        access_token = data.get("access")
        if access_token:
            self.set_cookie(response, settings.SIMPLE_JWT['AUTH_COOKIE'], access_token, settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'])

        # Optionally update refresh token cookie if rotated
        refresh_cookie_name = settings.SIMPLE_JWT.get("AUTH_COOKIE_REFRESH")
        if settings.SIMPLE_JWT.get("ROTATE_REFRESH_TOKENS", False):
            new_refresh_token = data.get("refresh")
            if new_refresh_token:
                self.set_cookie(response, refresh_cookie_name, new_refresh_token, settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'])

        return response
         
class LogoutView(APIView):
    def post(self,request,*args,**kwargs):
        response = Response("Successfully lgged out",status.HTTP_200_OK)

        response.delete_cookie(
            key=settings.SIMPLE_JWT['AUTH_COOKIE'],
            path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'],
            domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN'],
            samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE']
        )

        refresh_cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH')
        if refresh_cookie_name:
            response.delete_cookie(
                key=refresh_cookie_name,
                path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'], # Ensure this path matches how it was set
                domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN'],
                samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE']
            )
        try:
            refresh_token_value = request.data.get("refresh") # If client sends it in body
            if refresh_token_value:
                token = RefreshToken(refresh_token_value)
                token.blacklist()
        except Exception as e:
            pass

        return response


x=1
