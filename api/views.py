from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from app.serializers import ProductSerializer, OrderItemSerializer, ShopSerializer
from app.models import Product, Order, OrderItem, ShopUserAssign, Shop, User
from django.utils.timezone import now
from django.db.models import Sum, Q
from decimal import Decimal
from datetime import timedelta, datetime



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
        total_1 = 0
        total_2 = 0
        items = {}
        for x in order['items']:
            if int(x['qty']) > 0:
                items_ok = True
            product_id = x['product']
            product = Product.objects.get(id=product_id)
            price_type = x['priceType']
            if price_type == 'S':
                price1 = product.price1
                price2 = product.price2
            elif price_type == 'D':
                price1 = product.price1_d
                price2 = product.price2_d
            elif price_type == 'D2':
                price1 = product.price1_d2
                price2 = product.price2_d2
            x['price1'] = price1
            x['price2'] = price2
            # price = Decimal(product.prices[price_type])
            total_1 += int(x['qty']) * price1
            total_2 += int(x['qty']) * price2
            x['product'] = product
            x['sub_total1'] = int(x['qty']) * price1
            x['sub_total2'] = int(x['qty']) * price2

        if not items_ok:
            return Response({'errors': ['items']}, status=400)

        _order = Order.objects.create(
            user=request.user, shop_id=request.session.get('shop_id'),
            total1=total_1, total2=total_2,
            payment_type=order.get('payment_type', None),
            ts=now()
        )
        for x in order['items']:
            sub_total1 = x['sub_total1']
            sub_total2 = x['sub_total2']

            OrderItem.objects.create(
                product=x['product'], order=_order, price_type=x['priceType'],
                price1=x['price1'], quantity=int(x['qty']),
                price2=x['price2'],
                sub_total1=sub_total1, sub_total2=sub_total2,
                worker_sub_total=(sub_total1 + sub_total2)*product.worker_percent/100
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
            'total1': 0,
            'total2': 0,
            'serviceTotal': 0,
            'goodsTotal': 0
               }
        print(qs)
        for item in qs:
            res['total1'] += item.sub_total1
            res['total2'] += item.sub_total2
            res['goodsTotal'] += item.sub_total1
            res['serviceTotal'] += item.sub_total2
            if item.order.payment_type == 'N':
                res['cacheTotal'] += item.sub_total1 + item.sub_total2
            elif item.order.payment_type == 'B':
                res['bankTotal'] += item.sub_total1 + item.sub_total2
            elif item.order.payment_type == 'K':
                res['cardTotal'] += item.sub_total1 + item.sub_total2
        return Response(res)


class WorkScheduleView(APIView):
    def get(self,  request, *args, **kwargs):
        date_from = request.GET.get('dateFrom', now().date().strftime('%Y-%m-%d'))
        date_from = datetime.strptime(date_from, '%Y-%m-%d')
        date_to = request.GET.get('dateTo', (now()+timedelta(days=7)).date().strftime('%Y-%m-%d'))
        date_to = datetime.strptime(date_to, '%Y-%m-%d')
        current = date_from

        shops = Shop.objects.order_by('sort')
        # print(shops)
        _shops = []
        res = {'shop_x': {}, 'shops': _shops, 'schedule': [], 'dates': [],
               'users': list(User.objects.all().values('id', 'username'))
               }
        dates = []
        while current <= date_to:
            _d = current.strftime('%d.%m.%Y')
            res['dates'].append(_d)
            dates.append(_d)
            current += timedelta(days=1)

        for x in shops:
            res['shop_x'][x.id] = {'id': x.id, 'name': x.name}
            row = {'id': x.id, 'name': x.name, 'assign': []}
            qs = ShopUserAssign.objects.filter(shop=x, date__in=dates)
            _assign = {}
            for z in qs:
                _assign[z.date.strftime('%Y-%m-%d')] = z.user_id
            current = date_from + timedelta(days=0)
            assign = []
            while current <= date_to:
                current += timedelta(days=1)
                _dt = current.strftime('%Y-%m-%d')
                assign.append({'shop_id': x.id, 'date': _dt, 'user_id': _assign.get(_dt, None)})
            row['assign'] = assign
            res['shops'].append(row)

        return Response(res)






"""
parts=# alter user deployer with password 'WTjfUsj7aerpZu$z';
ALTER ROLE
parts=# alter user alx with password '93aYM$f9WrQhWvG^';
ALTER ROLE

"""

