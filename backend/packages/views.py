from rest_framework import generics
from rest_framework.permissions import IsAdminUser, IsAuthenticated # Adjust permissions as needed
from .models import Package
from .serializers import PackageSerializer


class PackageListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint that allows listing all Packages or creating a new one.
    Only admin users can create/list packages.
    """
    queryset = Package.objects.all().order_by('-created_at')
    serializer_class = PackageSerializer
    permission_classes = [IsAdminUser] # Example: Only admins can manage packages


class PackageRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint that allows retrieving, updating, or deleting a specific Package.
    Only admin users can manage packages.
    """
    queryset = Package.objects.all()
    serializer_class = PackageSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'pk' # The default lookup field for single objects