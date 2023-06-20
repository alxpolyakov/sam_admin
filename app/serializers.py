from rest_framework import serializers
from .models import KeyType, Product, ProductPrice, Shop, ShopStock
from django.db.models import Count, Q, F, Sum


class ProductSerializer(serializers.ModelSerializer):
    shop_stock = serializers.SerializerMethodField('get_shop_stock')

    def get_shop_stock(self, item):
        shop_id = self.context['request'].session.get('shop_id', 1)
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
        fields = ['id', 'sku', 'shop_stock', 'prices', 'is_active']


class KeyTypeSerializer(serializers.ModelSerializer):
    shop = None
    request = None
    products = serializers.SerializerMethodField('get_products')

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
        fields = ['id', 'name', 'products']


class ShopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shop
        fields = ['id', 'name', 'phone', 'time_on', 'time_off']
