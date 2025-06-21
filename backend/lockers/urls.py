
from django.urls import path
from .views import (
         LockerStationListView,request_unlock_box
)
#
app_name = 'lockers' # Recommended to set an app_name for namespacing URLs

urlpatterns = []
#
urlpatterns = [
    path('stations/', LockerStationListView.as_view(), name='locker-station-list'),
    path('unlock/', request_unlock_box, name='unlock-box'),
]
