from .views import CategoryProductsListAPIView, OrderCreateView, ReportView, WorkScheduleView
from django.urls import path

urlpatterns = [
    path('category/<category_id>/products/',
         CategoryProductsListAPIView.as_view(), name='category-products'),
    path('orders/save/', OrderCreateView.as_view(), name='order-create'),
    path('shop/report/', ReportView.as_view(), name='shop-report'),
    path('work-schedule/', WorkScheduleView.as_view(), name='work-schedule'),

]
