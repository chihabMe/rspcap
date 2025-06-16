from rest_framework import generics, permissions # Removed viewsets import
from .models import DeliveryEvent, PickupEvent, PaymentTransaction
from .serializers import (
    DeliveryEventSerializer,
    PickupEventSerializer,
    PaymentTransactionSerializer,
)

# --- DeliveryEvent Views ---
class DeliveryEventListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint that allows listing all Delivery Events or creating a new one.
    Only authenticated users can interact.
    """
    queryset = DeliveryEvent.objects.all().order_by('-created_at')
    serializer_class = DeliveryEventSerializer
    permission_classes = [permissions.IsAuthenticated]
    # filterset_fields and search_fields are handled by filters/search backend configurations
    # generally applied globally or explicitly in filtering/searching classes.
    # For now, these are not directly part of the generic view class definition here,
    # but would be configured through DjangoFilterBackend and SearchFilter.


class DeliveryEventRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint that allows retrieving, updating, or deleting a specific Delivery Event.
    Only authenticated users can interact.
    """
    queryset = DeliveryEvent.objects.all()
    serializer_class = DeliveryEventSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'


# --- PickupEvent Views ---
class PickupEventListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint for managing Pickup Events, allowing listing or creation.
    Only authenticated users can interact.
    """
    queryset = PickupEvent.objects.all().order_by('-created_at')
    serializer_class = PickupEventSerializer
    permission_classes = [permissions.IsAuthenticated]


class PickupEventRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint for handling a specific Pickup Event, allowing retrieval, update, or deletion.
    Only authenticated users can interact.
    """
    queryset = PickupEvent.objects.all()
    serializer_class = PickupEventSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'


# --- PaymentTransaction Views ---
class PaymentTransactionListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint for handling Payment Transactions, allowing listing or creation.
    Only authenticated users can interact.
    """
    queryset = PaymentTransaction.objects.all().order_by('-created_at')
    serializer_class = PaymentTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]


class PaymentTransactionRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint for handling a specific Payment Transaction, allowing retrieval, update, or deletion.
    Only authenticated users can interact.
    """
    queryset = PaymentTransaction.objects.all()
    serializer_class = PaymentTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'