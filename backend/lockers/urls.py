from django.urls import path
from .views import (
    LockerStationListCreateAPIView,
    LockerStationRetrieveUpdateDestroyAPIView,
    HardwareDeviceListCreateAPIView,
    HardwareDeviceRetrieveUpdateDestroyAPIView,
    LockerCompartmentListCreateAPIView,
    LockerCompartmentRetrieveUpdateDestroyAPIView,
)

app_name = 'lockers' # Recommended to set an app_name for namespacing URLs

urlpatterns = [
    # Locker Station URLs
    path('stations/', LockerStationListCreateAPIView.as_view(), name='lockerstation-list'),
    path('stations/<int:pk>/', LockerStationRetrieveUpdateDestroyAPIView.as_view(), name='lockerstation-detail'),

    # Hardware Device URLs
    path('devices/', HardwareDeviceListCreateAPIView.as_view(), name='hardwaredevice-list'),
    path('devices/<int:pk>/', HardwareDeviceRetrieveUpdateDestroyAPIView.as_view(), name='hardwaredevice-detail'),

    # Locker Compartment URLs
    path('compartments/', LockerCompartmentListCreateAPIView.as_view(), name='lockercompartment-list'),
    path('compartments/<int:pk>/', LockerCompartmentRetrieveUpdateDestroyAPIView.as_view(), name='lockercompartment-detail'),
]