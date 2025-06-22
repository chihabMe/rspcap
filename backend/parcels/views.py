import logging
from django.db import transaction
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Parcel, ParcelActivity
from .serializers import ParcelCreateSerializer, ParcelDetailSerializer
from lockers.models import LockerBox

logger = logging.getLogger(__name__)

class ParcelCreateView(generics.CreateAPIView):
    """
    API endpoint for a courier to create a parcel delivery.
    This is the final step in the drop-off workflow.
    POST /api/parcels/create/
    """
    queryset = Parcel.objects.all()
    serializer_class = ParcelCreateSerializer
    permission_classes = [IsAuthenticated] # Should be limited to Couriers

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        validated_data = serializer.validated_data
        box_id = validated_data.get('locker_box_id')
        
        try:
            with transaction.atomic():
                # Lock the box row to prevent race conditions
                box = LockerBox.objects.select_for_update().get(id=box_id, status=LockerBox.BoxStatus.AVAILABLE)

                # Create the parcel
                parcel = Parcel.objects.create(
                    courier=request.user,
                    locker_box=box,
                    tracking_number=validated_data['tracking_number'],
                    recipient_phone=validated_data['recipient_phone']
                )

                # Mark the box as occupied
                box.status = LockerBox.BoxStatus.OCCUPIED
                box.save()

                # Log the creation activity
                ParcelActivity.objects.create(
                    parcel=parcel,
                    activity_type=ParcelActivity.ActivityType.DROPPED_OFF,
                    notes=f"Dropped off by courier {request.user.email}."
                )

                # --- MOCK NOTIFICATION ---
                # In a real app, you would trigger a background task here.
                # from .tasks import send_pickup_sms
                # send_pickup_sms.delay(parcel.id)
                logger.info(f"SMS --> To: {parcel.recipient_phone}, Code: {parcel.pickup_code}")
                ParcelActivity.objects.create(
                    parcel=parcel,
                    activity_type=ParcelActivity.ActivityType.NOTIFICATION_SENT,
                    notes=f"Pickup code sent to {parcel.recipient_phone}."
                )
                # --- END MOCK ---

                logger.info(f"Successfully created parcel {parcel.id} in box {box.id}.")
                
                # Use the detail serializer to return the full object
                response_serializer = ParcelDetailSerializer(parcel)
                return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        except LockerBox.DoesNotExist:
            return Response({"detail": "The assigned locker box is no longer available."}, status=status.HTTP_409_CONFLICT)
        except Exception as e:
            logger.error(f"Error creating parcel: {e}", exc_info=True)
            return Response({"detail": "An internal error occurred."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# You can add List and Detail views for parcels for admin purposes later
class ParcelListView(generics.ListAPIView):
    queryset = Parcel.objects.all()
    serializer_class = ParcelDetailSerializer
    permission_classes = [IsAuthenticated] # Admin only

class ParcelDetailView(generics.RetrieveAPIView):
    queryset = Parcel.objects.all()
    serializer_class = ParcelDetailSerializer
    permission_classes = [IsAuthenticated] # Admin only
