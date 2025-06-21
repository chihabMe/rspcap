# users/urls.py
from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Registration and Email Verification
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('verify/', views.EmailVerificationView.as_view(), name='email_verify'),
    path('resend-verification/', views.ResendVerificationEmailView.as_view(), name='resend_verification'),
    
    # Password Management
    path('password/change/', views.PasswordChangeView.as_view(), name='password_change'),
    path('password/reset/', views.PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password/reset/confirm/', views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # Terms and Conditions
    path('terms/accept/', views.TermsAcceptanceView.as_view(), name='terms_accept'),
    
    # Account Management
    path('account/delete/', views.AccountDeletionView.as_view(), name='account_delete'),
    
    # Session Management
    path('logout/all/', views.LogoutAllSessionsView.as_view(), name='logout_all'),
]
