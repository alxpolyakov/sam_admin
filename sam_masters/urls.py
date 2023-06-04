from django.urls import path
from django.contrib import admin
from django.conf.urls.static import static
from django.conf import settings
from app.views import LoginView, HomeView, SMSRedirectView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('login/', LoginView.as_view(), name='account_login'),
    path('sms-password/', SMSRedirectView.as_view(), name='sms-password'),
    path('admin/', admin.site.urls),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
