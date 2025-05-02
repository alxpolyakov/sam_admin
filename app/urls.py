from django.urls import path, include
from django.contrib import admin
from django.conf.urls.static import static
from django.conf import settings
from app.views import LoginView, HomeView, SMSRedirectView, LogoutView, \
    WorkScheduleView, StockView, stock_report, ProductsView, \
    ProductsRequestView, \
    ProductAcceptView, JobReportView, RequestAcceptListView, \
    ProductRequestReport, \
    LoginControlView, set_shop, WorkersListView, ShopsListView, ReportCardView, \
    ScheduleConfigView, \
    ReportShopsView, ReportWorkersView, ProductsBalanceReport, \
    StorageAdminView, ProductAddView, RequestStatisticsView, OrderRequestView, \
    StockOnDateView, RequestsEquipView, RequestFromStockView, SuppliersView, \
    SupplierAddView, SupplierUpdateView, SupplierDeleteView, \
    OrderRequestToSupplierView, OrderRequestToSupplierEditView, StorageRefillReportView, StockCurrentView, \
    WorkScheduleMasterView, robots_txt

urlpatterns = [
    path('robots.txt', robots_txt),
    path('', HomeView.as_view(), name='home'),
    path('login/', LoginView.as_view(), name='account_login'),
    path('logout/', LogoutView.as_view(), name='account_logout'),
    path('sms-password/', SMSRedirectView.as_view(), name='sms-password'),
    path('set-shop/', set_shop, name='set-shop'),
    path('work-schedule/', WorkScheduleView.as_view(), name='work-schedule'),
    path('work-schedule-master/', WorkScheduleMasterView.as_view(), name='work-schedule-master'),
    path('schedule-config/', ScheduleConfigView.as_view(), name='schedule-config'),
    path('shop-stock/', StockView.as_view(), name='shop-stock'),
    path('shop-stock/<pk>/download/', stock_report, name='shop-stock-report'),
    path('products/', ProductsView.as_view(), name='products'),
    path('products-request/', ProductsRequestView.as_view(), name='products-request'),
    path('job-report/', JobReportView.as_view(), name='job-report'),
    path('products-accept/', ProductAcceptView.as_view(), name='products-accept'),
    path('product-add/', ProductAddView.as_view(), name='product-add'),
    path('request-statistics/', RequestStatisticsView.as_view(), name='request-statistics'),
    path('order-request', OrderRequestView.as_view(), name='order-request'),
    path('order-request-to-supplier/', OrderRequestToSupplierView.as_view(), name='order-request-to-supplier'),
    path('order-request-to-supplier/<int:pk>/', OrderRequestToSupplierEditView.as_view(),
         name='order-request-to-supplier-edit'),
    path('stock-on-date', StockOnDateView.as_view(), name='stock-on-date'),
    path('stock-current', StockCurrentView.as_view(), name='stock-current'),
    path('request-from-stock', RequestFromStockView.as_view(), name='request-from-stock'),

    # Suppliers CRUD
    path('supplier/', SuppliersView.as_view(), name='suppliers'),
    path('supplier/add/', SupplierAddView.as_view(), name='supplier-add'),
    path('supplier/<int:pk>/', SupplierUpdateView.as_view(), name='supplier-update'),
    path('supplier/<int:pk>/delete/', SupplierDeleteView.as_view(), name='supplier-delete'),

    # path('product-request-accept-report/', RequestAcceptListView.as_view(), name='product-request-accept-report'),
    path('product-request-report/', ProductRequestReport.as_view(), name='product-request-report'),
    path('login-control/', LoginControlView.as_view(), name='login-control'),
    path('workers/', WorkersListView.as_view(), name='workers-list'),
    path('shops/', ShopsListView.as_view(), name='shops-list'),
    path('report-card/', ReportCardView.as_view(), name='report-card'),
    path('report-shops/', ReportShopsView.as_view(), name='report-shops'),
    path('report-workers/', ReportWorkersView.as_view(), name='report-workers'),
    path('report-products-balance/', ProductsBalanceReport.as_view(), name='products-balance'),
    path('storage-admin/unprocessed/', StorageAdminView.as_view(new_only=True, to_storage=False),
         name='new-product-requests'),

    # комплектация от поставщиков
    path('storage-admin/requests-equip-suppliers/',
         RequestsEquipView.as_view(from_suppliers=True), name='supplier-requests-equip'),

    # комплектация со склада
    path('storage-admin/requests-equip-storage/', RequestsEquipView.as_view(from_suppliers=False),
         name='storage-requests-equip'),

    path('storage-admin/processed/', StorageAdminView.as_view(new_only=False, to_storage=False),
         name='storage-invoices'),
    path('storage-admin/refill-report/', StorageRefillReportView.as_view(),
         name='storage-refill-report')

]
