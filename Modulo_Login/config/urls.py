"""URLs raíz de SmartLock."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('', include('apps.accounts.urls')),
    path('', include('apps.lockers.urls')),
    path('api/', include('apps.lockers.urls_api')),
]
