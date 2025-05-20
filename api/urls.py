from .views import (
    CategoryProductsListAPIView, OrderView, ReportView, WorkScheduleView, ShopStockAPIview,
    OrgClientSearchView, ProductSearchView, ProductListEditView, ProductsRequestView,
    ProductRequestsListAPIView, ProductAcceptAPIView, LoginControlView, ShopListAPIView,
    UserListAPIView, UserSortView, ReportCardsView, ReportWorkersView, ReportShopsView,
    ReportShopView, GroupView, ProductsBalanceReport, ProductView, CityView, PositionView, StorageAdminView,
    AddItemToDocView, SendDoxToSuppliers, ProductRequestItemView, SupplierOrderViewSet, ProductAutocompleteView,
    SaveStockView
)

from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'supplier-orders', SupplierOrderViewSet, basename='supplier-order')
router.register(r'products-autocomplete', ProductAutocompleteView, basename='products-autocomplete')

urlpatterns = [
    path('', include(router.urls)),
    path('category/<category_id>/products/',
         CategoryProductsListAPIView.as_view(), name='category-products'),
    path('order/', OrderView.as_view(), name='order-create'),
    path('order/<pk>/', OrderView.as_view(), name='order-modify'),
    path('shop/report/', ReportView.as_view(), name='api-shop-report'),
    path('work-schedule/', WorkScheduleView.as_view(), name='api-work-schedule'),
    path('shop-stock/<pk>/', ShopStockAPIview.as_view(), name='shop-stock'),
    path('org-client-search/', OrgClientSearchView.as_view(), name='client-search'),
    path('product/<pk>/', ProductView.as_view(), name='product'),
    path('product-search/', ProductSearchView.as_view(), name='product-search'),
    path('products-request/', ProductsRequestView.as_view(), name='product-request'),
    path('product-requests-list/', ProductRequestsListAPIView.as_view(), name='product-requests-list'),
    path('product-requests-list/<pk>/', ProductRequestsListAPIView.as_view(), name='product-requests-list'),
    path('product-request/<pk>/add-item/', AddItemToDocView.as_view(), name='add-item-to-doc'),
    path('products-accept/', ProductAcceptAPIView.as_view(), name='products-accept'),
    path('products/', ProductListEditView.as_view(), name='products-edit'),
    path('login-control/', LoginControlView.as_view(), name='login-control'),
    path('shops/', ShopListAPIView.as_view(), name='shops'),
    path('workers/', UserListAPIView.as_view(), name='workers'),
    path('workers/sort/', UserSortView.as_view(), name='workers-sort'),
    path('workers/<pk>/delete/', UserListAPIView.as_view(), name='worker-delete'),
    path('workers/update/', UserListAPIView.as_view(), name='worker-update'),
    path('workers/add/', UserListAPIView.as_view(), name='worker-add'),
    path('report-cards/', ReportCardsView.as_view(), name='report-card'),
    path('reports/workers/', ReportWorkersView.as_view(), name='report-workers'),
    path('reports/shops/', ReportShopsView.as_view(), name='report-shops'),
    path('reports/shop/<pk>/', ReportShopView.as_view(), name='report-shop'),
    path('group/', GroupView.as_view(), name='group-list'),
    path('group/add/', GroupView.as_view(), name='group-add'),
    path('group/<pk>/edit/', GroupView.as_view(), name='group-edit'),
    path('reports/products-balance/', ProductsBalanceReport.as_view(), name='api-products-balance'),
    path('city/', CityView.as_view()),
    path('city/<pk>/', CityView.as_view()),
    path('position/', PositionView.as_view()),
    path('position/<pk>/', PositionView.as_view())
    ,
    path('storage-admin/unprocessed/', StorageAdminView.as_view(
        from_suppliers='off',
        new_only=True,
        all=False,
        to_storage=False,
    )),
    path('storage-admin/from-supplier/', StorageAdminView.as_view(
        from_suppliers=True,
    ), name='requests-equip-supplier'),
    path('storage-admin/from-storage/', StorageAdminView.as_view(
        from_suppliers=False,
        sent_only=False,
    ), name='requests-equip-storage'),

    path('storage-admin/processed/', StorageAdminView.as_view(
        new_only=False,
        all=False,
        to_storage=False,
        sent_only=True,
        from_suppliers=True,
        report_title='processed'
    )),
    path('storage-admin/processed/<pk>', StorageAdminView.as_view(
        new_only=False,
        all=False,
        to_storage=False,
        from_suppliers=False,
        report_title='processed'
    )),
    path('storage-admin/all-requests/', StorageAdminView.as_view(new_only=False, all=True, to_storage=False,
                                                                 from_suppliers=False, report_title='by_range')),
    path('storage-admin/supplier-requests/', StorageAdminView.as_view(new_only=False, all=True, from_suppliers=True,
                                                                      to_storage=False, report_title='suppliers')),
    path('storage-admin/storage-requests/', StorageAdminView.as_view(new_only=False, all=True, from_suppliers=False,
                                                                     to_storage=False, report_title='storage')),

    path('storage-admin/mail-suppliers/', SendDoxToSuppliers.as_view()),

    path('storage-admin/save-stock/<pk>', SaveStockView.as_view()),

    path('product-requests-item/<pk>', ProductRequestItemView.as_view(), name='product-requests-item')
]
