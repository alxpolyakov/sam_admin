from django.urls import path, include
from django.contrib import admin
from django.conf.urls.static import static
from django.conf import settings
from app.views import LoginView, HomeView, SMSRedirectView, LogoutView, \
    WorkScheduleView, StockView, stock_report, ProductsView, ProductsRequestView, \
    ProductRequestListView, JobReportView, RequestAcceptListView, ProductRequestReport, \
    LoginControlView, set_shop

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('login/', LoginView.as_view(), name='account_login'),
    path('logout/', LogoutView.as_view(), name='account_logout'),
    path('sms-password/', SMSRedirectView.as_view(), name='sms-password'),
    path('set-shop/', set_shop, name='set-shop'),
    path('work-schedule/', WorkScheduleView.as_view(), name='work-schedule'),
    path('shop-stock/', StockView.as_view(), name='shop-stock'),
    path('shop-stock/<pk>/download/', stock_report, name='shop-stock-report'),
    path('products/', ProductsView.as_view(), name='products'),
    path('products-request/', ProductsRequestView.as_view(), name='products-request'),
    path('job-report/', JobReportView.as_view(), name='job-report'),
    path('product-requests-list/', ProductRequestListView.as_view(), name='product-requests-list'),
    path('product-request-accept-report/', RequestAcceptListView.as_view(), name='product-request-accept-report'),
    path('product-request-report/', ProductRequestReport.as_view(), name='product-request-report'),
    path('login-control/', LoginControlView.as_view(), name='login-control')

]
