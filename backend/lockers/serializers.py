from rest_framework import serializers
from .models import LockerStation, LockerBox


class LockerBoxSerializer(serializers.ModelSerializer):

    
    size_display = serializers.CharField(source='get_size_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = LockerBox
        fields = [
            'id', 
            'box_number', 
            'size', 
            'size_display',
            'status', 
            'status_display',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class LockerStationListSerializer(serializers.ModelSerializer):

    
    available_boxes = serializers.SerializerMethodField()
    available_boxes_by_size = serializers.SerializerMethodField()
    total_boxes = serializers.SerializerMethodField()
    
    class Meta:
        model = LockerStation
        fields = [
            'id', 
            'name', 
            'location_description',
            'available_boxes',
            'available_boxes_by_size',
            'total_boxes',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_available_boxes(self, obj):
        """Get total count of available boxes."""
        return obj.boxes.filter(status=LockerBox.BoxStatus.AVAILABLE).count()
    
    def get_available_boxes_by_size(self, obj):
        """Get count of available boxes grouped by size."""
        available_boxes = obj.boxes.filter(status=LockerBox.BoxStatus.AVAILABLE)
        size_counts = {}
        
        for size_choice in LockerBox.BoxSize.choices:
            size_code, size_display = size_choice
            count = available_boxes.filter(size=size_code).count()
            size_counts[size_code] = {
                'count': count,
                'display': size_display
            }
        
        return size_counts
    
    def get_total_boxes(self, obj):
        """Get total count of boxes at this station."""
        return obj.boxes.count()


class LockerStationDetailSerializer(LockerStationListSerializer):
    """Detailed serializer for individual locker station with all boxes."""
    
    boxes = LockerBoxSerializer(many=True, read_only=True)
    
    class Meta(LockerStationListSerializer.Meta):
        fields = LockerStationListSerializer.Meta.fields + ['boxes', 'ip_address']
