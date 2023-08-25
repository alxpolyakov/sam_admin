from rest_framework import serializers
from .models import KeyType, Product, Shop, ShopStock, OrgClient, \
    ProductRequest, ProductRequestItem, Order, User, ProductAccept, Waste
from django.db.models import Count, Q, F, Sum
from decimal import Decimal


class ProductSerializer(serializers.ModelSerializer):
    shop_stock = serializers.SerializerMethodField('get_shop_stock')
    group_name = serializers.SerializerMethodField('get_group_name')

    def get_group_name(self, obj):
        return obj.group.name

    def get_shop_stock(self, item):
        try:
            shop_id = self.context['request'].session.get('shop_id', 1)
        except Exception as e:
            # print(e, type(e))
            shop_id = 1
        if hasattr(item, 'shop_qty'):
            return getattr(item, 'shop_qty')
        stock_record = ShopStock.objects.filter(product=item, shop_id=shop_id).first()
        if stock_record is None:
            return 0
        return stock_record.in_stock

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        return super().__init__(*args, **kwargs)

    class Meta:
        model = Product
        fields = ['id', 'sku', 'shop_stock', 'group_name',
                  'price1',
                  'price2',
                  'price1_d', 'price2_d',
                  'price1_d2', 'price2_d2',
                  'is_active']


class KeyTypeSerializer(serializers.ModelSerializer):
    shop = None
    request = None
    # products = serializers.SerializerMethodField('get_products')

    def get_products(self, item):
        shop = self.context.get('shop', None)
        if shop is not None:
            qs = ShopStock.objects.filter(product__group=item,
                                          shop=shop, in_stock__gt=0).values_list('product_id', flat=True)
            return list(qs)
        qs = item.products.values_list('id', flat=True)
        return list(qs)

    class Meta:
        model = KeyType
        fields = ['id', 'name', 'is_internal', 'is_active']


class ShopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shop
        fields = ['id', 'name', 'phone', 'time_on', 'time_off', 'city_id']


class WasteSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ['waste_qty', 'back_qty', 'total1', 'total2', 'ts', 'id']
        model = Waste


class OrderSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField('get_name')
    # ts = serializers.SerializerMethodField('get_ts')
    type = serializers.SerializerMethodField('get_type')
    product = ProductSerializer()
    user = serializers.SerializerMethodField('get_user')
    waste_qty = serializers.SerializerMethodField()
    back_qty = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField('get_price')
    total = serializers.SerializerMethodField('get_total')
    shop = ShopSerializer()
    waste = WasteSerializer(many=True)

    def get_total(self, obj):
        if obj.total1 is None:
            obj.total1 = 0
        if obj.total2 is None:
            obj.total2 = 0

        return Decimal(obj.total1) + Decimal(obj.total2)

    def get_price(self, obj):
        if obj.total1 is None:
            obj.total1 = 0
        if obj.total2 is None:
            obj.total2 = 0
        if obj.quantity == 0:
            return obj.price1 + obj.price2
        return Decimal(obj.total1) + Decimal(obj.total2)/obj.quantity

    def get_waste_qty(self, obj):
        if hasattr(obj, 'waste_qty'):
            return obj.waste_qty
        return

    def get_back_qty(self, obj):
        if hasattr(obj, 'back_qty'):
            return obj.back_qty
        return
    def get_user(self, obj):
        return {'id': obj.user.id, 'username': obj.user.username}

    def get_name(self, obj):
        return obj.product.sku

    def get_type(self, obj):
        return obj.product.type


    class Meta:
        model = Order
        fields = ['id', 'price_type', 'price1', 'price2', 'name', 'price',
                  'quantity', 'total1', 'total2', 'type',
                  'worker_sub_total', 'ts', 'product', 'user', 'shop',
                  'payment_type', 'total',
                  'waste_qty', 'back_qty', 'waste']


class OrgClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrgClient
        fields = ['id', 'unp', 'name']


class ProductsRequestItemSerializer(serializers.ModelSerializer):
    item = ProductSerializer()
    user_name = serializers.SerializerMethodField('get_user_name')

    def get_user_name(self, obj):
        try:
            return obj.request.user.name
        except AttributeError:
            return None

    class Meta:
        fields = ['id', 'item', 'qty', 'comment', 'user_name']
        model = ProductRequestItem


class ProductsRequestSerializer(serializers.ModelSerializer):
    items = ProductsRequestItemSerializer(many=True)

    class Meta:
        model = ProductRequest
        fields = ['id', 'ts', 'items', 'is_received']


class UserSerializer(serializers.ModelSerializer):
    gids = serializers.SerializerMethodField('get_gids')

    def get_gids(self, obj):
        return obj.get_gids()
    class Meta:
        model = User
        fields = ['id', 'username', 'gids']


class ProductAcceptSerializer(serializers.ModelSerializer):
    product = ProductSerializer()

    class Meta:
        fields = ['id', 'shop_id', 'user_id', 'product', 'ts']
        model = ProductAccept

