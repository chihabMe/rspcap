
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
from rest_framework.permissions import AllowAny, IsAuthenticated 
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
        serializer.is_valid(raise_exception=True)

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
    """
    Logs out the user by blacklisting their refresh token and deleting auth cookies.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # First, attempt to get the refresh token from the httpOnly cookie
        refresh_token_value = request.COOKIES.get(settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH'))

        # If not in cookie, fall back to checking the request body
        if not refresh_token_value:
            refresh_token_value = request.data.get("refresh")

        # Blacklist the token if we found it
        if refresh_token_value:
            try:
                token = RefreshToken(refresh_token_value)
                token.blacklist()
            except TokenError:
                # This can happen if the token is already expired or invalid
                pass

        # Prepare a response and delete the cookies from the user's browser
        response = Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)

        access_cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE')
        refresh_cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH')

        if access_cookie_name:
            response.delete_cookie(
                key=access_cookie_name,
                path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'],
                domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN']
            )
        if refresh_cookie_name:
            response.delete_cookie(
                key=refresh_cookie_name,
                path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'],
                domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN']
            )

        return response


class LogoutAllSessionsView(APIView):
    """
    Logs out the user from all sessions/devices by blacklisting all their
    outstanding refresh tokens.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # 1. Blacklist all outstanding tokens for the user
        # We only need to blacklist the refresh tokens. Access tokens will expire shortly.
        tokens = OutstandingToken.objects.filter(user=request.user)
        for token in tokens:
            # The OutstandingToken object has a relationship to the BlacklistedToken
            # model. Just creating a BlacklistedToken with the outstanding token
            # is enough to blacklist it.
            BlacklistedToken.objects.get_or_create(token=token)

        # 2. Prepare a response to also log out the current device
        response = Response(
            {"detail": "Successfully logged out from all devices."},
            status=status.HTTP_200_OK
        )

        # 3. Delete the authentication cookies from the client's browser
        # This is important to log out the current session immediately.
        access_cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE')
        refresh_cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE_REFRESH')

        if access_cookie_name:
            response.delete_cookie(
                key=access_cookie_name,
                path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'],
                domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN']
            )

        if refresh_cookie_name:
            response.delete_cookie(
                key=refresh_cookie_name,
                path=settings.SIMPLE_JWT['AUTH_COOKIE_PATH'], # Use the same path as set during login
                domain=settings.SIMPLE_JWT['AUTH_COOKIE_DOMAIN']
            )

        return response



