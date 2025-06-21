from django.contrib.auth import get_user_model, logout
from django.contrib.sessions.models import Session
from django.utils import timezone
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .serializers import (
    UserRegistrationSerializer,
    EmailVerificationSerializer,
    PasswordChangeSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    TermsAcceptanceSerializer,
    AccountDeletionSerializer
)
from .models import EmailVerificationToken, PasswordResetToken
from common.permissions import IsActiveUser, HasAcceptedTerms, IsNotDeleted, ActiveUserWithTerms
from .utils import (
    create_password_reset_token,
    send_password_reset_email,
    send_welcome_email,
    send_account_deletion_notification
)

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    """
    User registration endpoint that sends verification email
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        return Response({
            'message': 'Registration successful. Please check your email for verification instructions.',
            'user_id': user.id,
            'email': user.email
        }, status=status.HTTP_201_CREATED)


class EmailVerificationView(APIView):
    """
    Email verification endpoint
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Handle GET request with token in query params"""
        token = request.query_params.get('token')
        if not token:
            return Response({
                'error': 'Token is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return self._verify_token(token)
    
    def post(self, request):
        """Handle POST request with token in body"""
        serializer = EmailVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data['token']
        
        return self._verify_token(token)
    
    def _verify_token(self, token):
        try:
            verification_token = EmailVerificationToken.objects.get(token=token)
            
            if not verification_token.is_valid():
                return Response({
                    'error': 'Token is invalid or expired'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Activate user
            user = verification_token.user
            user.is_active = True
            user.save()
            
            # Mark token as used
            verification_token.is_used = True
            verification_token.save()
            
            # Send welcome email
            try:
                send_welcome_email(user)
            except Exception as e:
                # Don't fail if welcome email fails
                pass
            
            return Response({
                'message': 'Email verified successfully. Your account is now active.',
                'user_id': user.id
            }, status=status.HTTP_200_OK)
            
        except EmailVerificationToken.DoesNotExist:
            return Response({
                'error': 'Invalid token'
            }, status=status.HTTP_400_BAD_REQUEST)


class PasswordChangeView(APIView):
    """
    Password change endpoint (requires old password)
    """
    permission_classes = [IsAuthenticated, IsActiveUser, IsNotDeleted]
    serializer_class =  PasswordChangeSerializer

    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={'request': request, 'user': request.user}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    """
    Password reset request endpoint (sends email)
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        
        try:
            user = User.objects.get(email=email, is_active=True, is_deleted=False)
            
            # Create reset token
            reset_token = create_password_reset_token(user)
            
            # Send reset email
            try:
                send_password_reset_email(user, reset_token)
            except Exception as e:
                return Response({
                    'error': 'Failed to send password reset email'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        except User.DoesNotExist:
            # Don't reveal whether email exists or not
            pass
        
        return Response({
            'message': 'If your email is registered, you will receive password reset instructions.'
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    """
    Password reset confirmation endpoint
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Handle GET request with token in query params (for email links)"""
        token = request.query_params.get('token')
        if not token:
            return Response({
                'error': 'Token is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Just validate token exists and is valid
        try:
            reset_token = PasswordResetToken.objects.get(token=token)
            if not reset_token.is_valid():
                return Response({
                    'error': 'Token is invalid or expired'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            return Response({
                'message': 'Token is valid. You can now reset your password.',
                'token': token
            }, status=status.HTTP_200_OK)
            
        except PasswordResetToken.DoesNotExist:
            return Response({
                'error': 'Invalid token'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    def post(self, request):
        """Handle POST request to actually reset password"""
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        return Response({
            'message': 'Password reset successfully'
        }, status=status.HTTP_200_OK)


class TermsAcceptanceView(APIView):
    """
    Terms and conditions acceptance endpoint
    """
    permission_classes = [IsAuthenticated, IsActiveUser, IsNotDeleted]
    
    def post(self, request):
        serializer = TermsAcceptanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        request.user.accept_terms()
        
        return Response({
            'message': 'Terms and conditions accepted successfully'
        }, status=status.HTTP_200_OK)
    
    def get(self, request):
        """Check if user has accepted terms"""
        return Response({
            'accepted_terms': request.user.accepted_terms,
            'accepted_at': request.user.terms_accepted_at
        }, status=status.HTTP_200_OK)


class AccountDeletionView(APIView):
    """
    Account deletion endpoint (soft delete)
    """
    permission_classes = [IsAuthenticated, IsActiveUser, IsNotDeleted]
    
    def post(self, request):
        serializer = AccountDeletionSerializer(data=request.data, user=request.user)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.save()
        
        # Send deletion confirmation email
        try:
            send_account_deletion_notification(user)
        except Exception as e:
            # Don't fail if email fails
            pass
        
        # Logout user from current session
        logout(request)
        
        return Response({
            'message': 'Account deleted successfully'
        }, status=status.HTTP_200_OK)


class LogoutAllSessionsView(APIView):
    """
    Logout from all sessions/devices
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        
        # If using session authentication, delete all sessions for this user
        if hasattr(request, 'session'):
            # Get all sessions and delete those belonging to this user
            all_sessions = Session.objects.filter(expire_date__gte=timezone.now())
            for session in all_sessions:
                session_data = session.get_decoded()
                if session_data.get('_auth_user_id') == str(user.id):
                    session.delete()
        
        # If using JWT tokens, you would need to implement token blacklisting
        # This depends on your JWT implementation (e.g., django-rest-framework-simplejwt)
        # Example for SimpleJWT:
        # try:
        #     from rest_framework_simplejwt.tokens import RefreshToken
        #     from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
        #     
        #     # Get all refresh tokens for this user and blacklist them
        #     tokens = RefreshToken.objects.filter(user=user)
        #     for token in tokens:
        #         BlacklistedToken.objects.create(token=token)
        # except ImportError:
        #     pass
        
        return Response({
            'message': 'Logged out from all sessions successfully'
        }, status=status.HTTP_200_OK)


class ResendVerificationEmailView(APIView):
    """
    Resend verification email endpoint
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({
                'error': 'Email is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(email=email, is_active=False, is_deleted=False)
            
            # Create new verification token
            from .utils import create_email_verification_token, send_verification_email
            verification_token = create_email_verification_token(user)
            
            # Send verification email
            try:
                send_verification_email(user, verification_token)
            except Exception as e:
                return Response({
                    'error': 'Failed to send verification email'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            return Response({
                'message': 'Verification email sent successfully'
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            # Don't reveal whether email exists or not
            return Response({
                'message': 'If your email is registered and unverified, you will receive verification instructions.'
            }, status=status.HTTP_200_OK)
