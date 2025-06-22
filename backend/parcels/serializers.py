
from rest_framework import serializers
from .models import Parcel, ParcelActivity
from lockers.models import LockerBox
from lockers.serializers import LockerBoxSerializer # Re-use the locker serializer

class ParcelActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = ParcelActivity
        fields = ['activity_type', 'notes', 'created_at']

class ParcelDetailSerializer(serializers.ModelSerializer):
    """Serializer for viewing the details of a parcel."""
    locker_box = LockerBoxSerializer(read_only=True)
    activities = ParcelActivitySerializer(many=True, read_only=True)
    courier_email = serializers.EmailField(source='courier.email', read_only=True)
    
    class Meta:
        model = Parcel
        fields = [
            'id', 'tracking_number', 'recipient_phone', 'status',
            'pickup_code', 'locker_box', 'courier_email', 'activities',
            'created_at', 'collected_at'
        ]

class ParcelCreateSerializer(serializers.ModelSerializer):
    """Serializer for the courier to create a new parcel delivery."""
    locker_box_id = serializers.IntegerField(write_only=True, help_text="The ID of the box assigned by the /assign-box/ endpoint.")

    class Meta:
        model = Parcel
        fields = ['tracking_number', 'recipient_phone', 'locker_box_id']

    def validate_locker_box_id(self, value):
        """Check if the provided locker box is valid and available."""
        try:
            box = LockerBox.objects.get(id=value)
            if box.status != LockerBox.BoxStatus.AVAILABLE:
                raise serializers.ValidationError("This locker box is not available.")
        except LockerBox.DoesNotExist:
            raise serializers.ValidationError("A locker box with this ID does not exist.")
        return value

    def create(self, validated_data):
        # The create logic is handled in the view to ensure transactional integrity.
        # This serializer is primarily for validation.
        return super().create(validated_data)
