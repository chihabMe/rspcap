from django.urls import path
from . import views

urlpatterns = [
    # Main endpoint for couriers to create a delivery
    path('create/', views.ParcelCreateView.as_view(), name='parcel-create'),
    # Admin endpoints to view parcel data
    path('', views.ParcelListView.as_view(), name='parcel-list'),
    path('<int:pk>/', views.ParcelDetailView.as_view(), name='parcel-detail'),
]
