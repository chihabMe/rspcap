from rest_framework import serializers
from .models import LockerStation, HardwareDevice, LockerCompartment

class LockerStationSerializer(serializers.ModelSerializer):
    """
    Serializer for the LockerStation model.
    Handles creation, update, and retrieval of locker station data.
    """
    class Meta:
        model = LockerStation
        fields = [
            'id', 'name', 'station_id', 'status', 'description',
            'total_compartments', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at'] # These fields are set automatically

class HardwareDeviceSerializer(serializers.ModelSerializer):
    """
    Serializer for the HardwareDevice model.
    Manages hardware device data, including its association with a LockerStation.
    """
    class Meta:
        model = HardwareDevice
        fields = [
            'id', 'device_type', 'serial_number', 'name', 'station',
            'ip_address', 'port', 'rs485_address', 'parent_device',
            'status', 'firmware_version', 'last_heartbeat',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'last_heartbeat']

class LockerCompartmentSerializer(serializers.ModelSerializer):
    """
    Serializer for the LockerCompartment model.
    Handles compartment data, linking to its station and controlling hardware.
    """
    # By default, ForeignKey fields (station, cu_device) will be represented by their PKs (IDs).
    # current_package is a OneToOneField which will also be represented by its PK.
    # It's set as read_only because its value is managed when a package is assigned/removed.
    current_package = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = LockerCompartment
        fields = [
            'id', 'station', 'compartment_number', 'size', 'status',
            'lock_status', 'is_light_on', 'cu_device',
            'lock_address_on_cu', 'current_package',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']