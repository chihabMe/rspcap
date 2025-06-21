# views.py
import logging
from django.db import transaction
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.permissions import IsAuthenticated
from .models import LockerStation, LockerBox
from .serializers import LockerStationListSerializer, LockerBoxSerializer

logger = logging.getLogger(__name__)


class LockerStationListView(generics.ListAPIView):


    queryset = LockerStation.objects.select_related().prefetch_related('boxes').all()
    serializer_class = LockerStationListSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    permission_classes = [IsAuthenticated]
    filterset_fields = ['name']
    search_fields = ['name', 'location_description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']  # Default ordering


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_unlock_box(request):
    """
    API endpoint to request unlocking of an available locker box.
    
    Expected payload:
    {
        "locker_station_id": <int>,
        "package_size": "SMALL"|"MEDIUM"|"LARGE"
    }
    """
    # Input validation
    station_id = request.data.get('locker_station_id')
    package_size = request.data.get('package_size')
    
    # Validate required fields
    if not station_id or not package_size:
        logger.warning(f"Invalid request from user {request.user.id}: missing required fields")
        return Response(
            {
                "error": "Validation failed",
                "detail": "Both 'locker_station_id' and 'package_size' are required."
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate package size
    valid_sizes = [choice[0] for choice in LockerBox.BoxSize.choices]
    if package_size not in valid_sizes:
        return Response(
            {
                "error": "Invalid package size",
                "detail": f"Package size must be one of: {', '.join(valid_sizes)}"
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    
    try:
        # Use select_for_update to prevent race conditions
        with transaction.atomic():
            try:
                station = LockerStation.objects.select_for_update().get(id=station_id)
            except LockerStation.DoesNotExist:
                logger.warning(f"Station {station_id} not found for user {request.user.id}")
                return Response(
                    {
                        "error": "Station not found",
                        "detail": f"Locker station with ID {station_id} does not exist."
                    }, 
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Find an available box of the desired size with row-level locking
            available_box = LockerBox.objects.select_for_update().filter(
                station=station,
                size=package_size,
                status=LockerBox.BoxStatus.AVAILABLE
            ).first()
            
            if not available_box:
                logger.info(f"No available {package_size} box at station {station.name} for user {request.user.id}")
                return Response(
                    {
                        "error": "No available box",
                        "detail": f"No available {package_size.lower()} box at station '{station.name}'."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Update box status
            available_box.status = LockerBox.BoxStatus.OCCUPIED
            available_box.save(update_fields=['status', 'updated_at'])
            
            # Log successful operation
            logger.info(
                f"Box {available_box.box_number} at station {station.name} "
                f"unlocked for user {request.user.id}"
            )
            
            # Serialize the box data
            serializer = LockerBoxSerializer(available_box)
            
            return Response({
                "success": True,
                "message": f"Box {available_box.box_number} unlocked at station '{station.name}'.",
                "box": serializer.data,
                "station": {
                    "id": station.id,
                    "name": station.name,
                    "location_description": station.location_description
                }
            }, status=status.HTTP_200_OK)
            
    except Exception as e:
        logger.error(f"Unexpected error in request_unlock_box: {str(e)}", exc_info=True)
        return Response(
            {
                "error": "Internal server error",
                "detail": "An unexpected error occurred. Please try again later."
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# serializers.py
