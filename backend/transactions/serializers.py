from rest_framework import serializers
from .models import DeliveryEvent, PickupEvent, PaymentTransaction
# You might want to import serializers from other apps if you plan to nest them
# from packages.serializers import PackageSerializer
# from users.serializers import UserSerializer
# from lockers.serializers import LockerCompartmentSerializer, LockerStationSerializer, HardwareDeviceSerializer


class DeliveryEventSerializer(serializers.ModelSerializer):
    """
    Serializer for the DeliveryEvent model.
    Handles creation, update, and retrieval of package delivery event data.
    """
    class Meta:
        model = DeliveryEvent
        fields = [
            'id', 'package', 'courier', 'locker_compartment', 'locker_station',
            'delivery_method', 'status', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
        extra_kwargs = {
            'courier': {'required': False, 'allow_null': True},
            'locker_compartment': {'required': False, 'allow_null': True},
            'locker_station': {'required': False, 'allow_null': True},
        }


class PickupEventSerializer(serializers.ModelSerializer):
    """
    Serializer for the PickupEvent model.
    Manages package pickup event data.
    """
    class Meta:
        model = PickupEvent
        fields = [
            'id', 'package', 'recipient', 'locker_compartment', 'locker_station',
            'pickup_method', 'status', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
        extra_kwargs = {
            'recipient': {'required': False, 'allow_null': True},
            'locker_compartment': {'required': False, 'allow_null': True},
            'locker_station': {'required': False, 'allow_null': True},
        }


class PaymentTransactionSerializer(serializers.ModelSerializer):
    """
    Serializer for the PaymentTransaction model.
    Handles payment record data.
    """
    class Meta:
        model = PaymentTransaction
        fields = [
            'id', 'package', 'payer', 'transaction_type', 'amount',
            'payment_method', 'status', 'transaction_id', 'hardware_device',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'status', 'transaction_id'] # Status and ID often managed by payment gateway
        extra_kwargs = {
            'package': {'required': False, 'allow_null': True},
            'payer': {'required': False, 'allow_null': True},
            'hardware_device': {'required': False, 'allow_null': True},
            'transaction_id': {'required': False, 'allow_null': True}, # Can be set later by gateway response
            'notes': {'required': False, 'allow_null': True},
        }