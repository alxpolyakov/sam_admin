from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from app.serializers import ProductSerializer, OrderItemSerializer
from app.models import Product, Order, OrderItem
from django.utils.timezone import now
from django.db.models import Sum, Q
from decimal import Decimal



class CategoryProductsListAPIView(ListAPIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        cat_id = self.kwargs.get('category_id', 0)
        shop_id = self.request.session.get('shop_id', None)
        qs = Product.objects.filter(
            is_active=True, group__id=cat_id
        ).annotate(
            shop_qty=Sum('shop_stock__in_stock', filter=Q(shop_stock__shop_id=shop_id))
        ).order_by('sku')
        return qs


class OrderCreateView(APIView):
    def post(self, request, *args, **kwargs):
        data = request.data
        order = data['order']
        if order.get('payment_type', None) is None:
            return Response({'errors': ['payment_type']}, status=400)
        items_ok = False
        total = 0
        items = {}
        for x in order['items']:
            if int(x['qty']) > 0:
                items_ok = True
            product_id = x['product']
            product = Product.objects.get(id=product_id)
            price_type = x['priceType']
            price = Decimal(product.prices[price_type])
            total += int(x['qty']) * price
            x['product'] = product

        if not items_ok:
            return Response({'errors': ['items']}, status=400)

        _order = Order.objects.create(
            user=request.user, shop_id=request.session.get('shop_id'),
            total=total,
            payment_type=order.get('payment_type', None),
            ts=now()
        )
        for x in order['items']:
            sub_total = Decimal(x['product'].prices[price_type])*int(x['qty'])

            OrderItem.objects.create(
                product=x['product'], order=_order, price_type=x['priceType'],
                price=x['product'].prices[price_type], quantity=int(x['qty']),
                sub_total=sub_total, worker_sub_total=sub_total*product.worker_percent/100
            )
        return Response({'order': _order.id})


class ReportView(APIView):
    def get(self, request, *args, **kwargs):
        date_from = request.GET.get('dateFrom', now().date())
        date_to = request.GET.get('dateTo', now().date())
        qs = OrderItem.objects.filter(
            order__ts__gte=date_from, order__ts__lte=date_to,
            order__user=request.user, order__shop_id=request.session.get('shop_id')
                                      ).select_related('order', 'product')
        ser = OrderItemSerializer(qs, many=True)
        res = {
            'items': ser.data,
            'workerTotal': 0,
            'cacheTotal': 0,
            'cardTotal': 0,
            'bankTotal': 0,
            'total': 0,
            'serviceTotal': 0,
            'goodsTotal': 0
               }
        for item in qs:
            res['total'] += item.sub_total
            if item.product.type == 'G':
                res['goodsTotal'] += item.sub_total
            else:
                res['serviceTotal'] += item.sub_total
            if item.order.payment_type == 'N':
                res['cacheTotal'] += item.sub_total
            elif item.order.payment_type == 'B':
                res['bankTotal'] += item.sub_total
            elif item.order.payment_type == 'K':
                res['cardTotal'] += item.sub_total
        return Response(res)



"""
parts=# alter user deployer with password 'WTjfUsj7aerpZu$z';
ALTER ROLE
parts=# alter user alx with password '93aYM$f9WrQhWvG^';
ALTER ROLE

"""

