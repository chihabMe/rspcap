from django.urls import path
from .views import (
    DeliveryEventListCreateAPIView,
    DeliveryEventRetrieveUpdateDestroyAPIView,
    PickupEventListCreateAPIView,
    PickupEventRetrieveUpdateDestroyAPIView,
    PaymentTransactionListCreateAPIView,
    PaymentTransactionRetrieveUpdateDestroyAPIView,
)

app_name = 'transactions' # Recommended to set an app_name for namespacing URLs

urlpatterns = [
    # Delivery Event URLs
    path('delivery-events/', DeliveryEventListCreateAPIView.as_view(), name='deliveryevent-list'),
    path('delivery-events/<int:pk>/', DeliveryEventRetrieveUpdateDestroyAPIView.as_view(), name='deliveryevent-detail'),

    # Pickup Event URLs
    path('pickup-events/', PickupEventListCreateAPIView.as_view(), name='pickupevent-list'),
    path('pickup-events/<int:pk>/', PickupEventRetrieveUpdateDestroyAPIView.as_view(), name='pickupevent-detail'),

    # Payment Transaction URLs
    path('payment-transactions/', PaymentTransactionListCreateAPIView.as_view(), name='paymenttransaction-list'),
    path('payment-transactions/<int:pk>/', PaymentTransactionRetrieveUpdateDestroyAPIView.as_view(), name='paymenttransaction-detail'),
]