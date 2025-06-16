from rest_framework import generics
from rest_framework.permissions import IsAdminUser, IsAuthenticated # Add permissions as needed

from .models import LockerStation, HardwareDevice, LockerCompartment
from .serializers import LockerStationSerializer, HardwareDeviceSerializer, LockerCompartmentSerializer


# --- LockerStation Views ---
class LockerStationListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint that allows listing all Locker Stations or creating a new one.
    Accessible by admin users only.
    """
    queryset = LockerStation.objects.all().order_by('name')
    serializer_class = LockerStationSerializer
    permission_classes = [IsAdminUser]

class LockerStationRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint that allows retrieving, updating, or deleting a specific Locker Station.
    Accessible by admin users only.
    """
    queryset = LockerStation.objects.all()
    serializer_class = LockerStationSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'pk' # Default is 'pk', but good to be explicit


# --- HardwareDevice Views ---
class HardwareDeviceListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint that allows listing all Hardware Devices or creating a new one.
    Accessible by admin users only.
    """
    queryset = HardwareDevice.objects.all().order_by('station__name', 'name')
    serializer_class = HardwareDeviceSerializer
    permission_classes = [IsAdminUser]

class HardwareDeviceRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint that allows retrieving, updating, or deleting a specific Hardware Device.
    Accessible by admin users only.
    """
    queryset = HardwareDevice.objects.all()
    serializer_class = HardwareDeviceSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'pk'


# --- LockerCompartment Views ---
class LockerCompartmentListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint that allows listing all Locker Compartments or creating a new one.
    Accessible by admin users only.
    """
    queryset = LockerCompartment.objects.all().order_by('station__name', 'compartment_number')
    serializer_class = LockerCompartmentSerializer
    permission_classes = [IsAdminUser]

class LockerCompartmentRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint that allows retrieving, updating, or deleting a specific Locker Compartment.
    Accessible by admin users only.
    """
    queryset = LockerCompartment.objects.all()
    serializer_class = LockerCompartmentSerializer
    permission_classes = [IsAdminUser]
    lookup_field = 'pk'