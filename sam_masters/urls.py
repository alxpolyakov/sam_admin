from django.urls import path, include
from django.contrib import admin
from django.conf.urls.static import static
from django.conf import settings
import os

urlpatterns = [
    path('', include('app.urls')),
    path('admin/', admin.site.urls),
    path('api/', include(('api.urls',  'api',))),
    # path("__debug__/", include("debug_toolbar.urls")),
]
if os.getenv('SHOW_DEBUG_TOOLBAR'):
    urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

