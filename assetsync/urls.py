from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('management.urls')),  # Include URLs from the management app
]

# In development, serve user-uploaded media files via runserver
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # You generally don't need this for STATIC during dev, but harmless if you prefer:
    # urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
