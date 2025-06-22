from django.urls import path
from . import views

app_name = 'auth'

urlpatterns = [
        path("login/",views.LoginView.as_view(),name='login'),
        path("logout/",views.LogoutView.as_view(),name='logout'),
        path('logout/all/', views.LogoutAllSessionsView.as_view(), name='logout_all'),
        path("refresh/",views.RefreshTokenView.as_view(),name='refresh_token'),
        path("me/",views.MeView.as_view(),name='me'),
        ]
