from django.urls import path
from .views import (
    PackageListCreateAPIView,
    PackageRetrieveUpdateDestroyAPIView,
)

app_name = 'packages' # Recommended to set an app_name for namespacing URLs

urlpatterns = [
    # Package URLs
    path('packages/', PackageListCreateAPIView.as_view(), name='package-list'),
    path('packages/<int:pk>/', PackageRetrieveUpdateDestroyAPIView.as_view(), name='package-detail'),
]