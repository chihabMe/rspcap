


from django.contrib import admin
from django.urls import path,include
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
]

# version 1 apis
v1 = [
    path('api/v1/users/', include('users.urls',namespace='users')),
    path('api/v1/auth/', include('authentication.urls',namespace='auth')),
    path('api/v1/lockers/', include('lockers.urls',namespace='lockers')), 
    # path('api/v1/packages/', include('packages.urls',namespace='packages')), 
    # path('api/v1/transactions/', include('transactions.urls',namespace='transactions')), 
        ]
urlpatterns += v1
if settings.DEBUG:
    urlpatterns += [path('api-auth/', include('rest_framework.urls'))]
