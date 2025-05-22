from rest_framework import serializers
from .models import KeyType, Product, Shop, ShopStock, OrgClient, \
    ProductRequest, ProductRequestItem, Order, User, ProductAccept, Waste, \
    ProductRequestDocument, Position, City, SupplierOrder, Supplier, ShopUserAssign, AuthLog, SupplierOrderItem, \
    SupplierOrderAccept
from django.db.models import Count, Q, F, Sum
from decimal import Decimal
from django.utils.timezone import now, localtime
from datetime import timedelta, datetime


class ProductCreateSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        validated_data['worker_percent'] = validated_data['group'].percent
        print(validated_data)
        res = super(ProductCreateSerializer, self).create(validated_data)
        return res

    class Meta:
        model = Product
        fields = ['id', 'sku', 'group', 'type',
                  'price1', 'worker_percent',
                  'price2',
                  'price1_d', 'price2_d',
                  'price1_d2', 'price2_d2',
                  'is_active']


class UserCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'phone', 'city',
        ]


class ProductSerializer(serializers.ModelSerializer):
    shop_stock = serializers.SerializerMethodField('get_shop_stock')
    group_name = serializers.SerializerMethodField('get_group_name')
    type = serializers.SerializerMethodField('get_type')
    is_discounted = serializers.SerializerMethodField('get_is_discounted')
    is_unlimited = serializers.SerializerMethodField('get_is_unlimited')
    price1 = serializers.SerializerMethodField('get_price1')
    price2 = serializers.SerializerMethodField('get_price2')
    price1_d = serializers.SerializerMethodField('get_price1_d')
    price2_d = serializers.SerializerMethodField('get_price2_d')
    price1_d2 = serializers.SerializerMethodField('get_price1_d2')
    price2_d2 = serializers.SerializerMethodField('get_price2_d2')

    def get_price1(self, obj):
        if obj.group.product_type == 'S':
            return 0
        return float(obj.price1) if obj.price1 > 0 else float(obj.price2)

    def get_price2(self, obj):
        if obj.group.product_type == 'G':
            return 0
        return float(obj.price2) if obj.price2 > 0 else float(obj.price1)

    def get_price1_d(self, obj):
        if obj.group.product_type == 'S':
            return 0
        return float(obj.price1_d) if obj.price1_d > 0 else float(obj.price2_d)

    def get_price2_d(self, obj):
        if obj.group.product_type == 'G':
            return 0
        return float(obj.price2_d) if obj.price2_d > 0 else float(obj.price1_d)

    def get_price1_d2(self, obj):
        if obj.group.product_type == 'S':
            return 0
        return float(obj.price1_d2) if obj.price1_d2 > 0 else float(obj.price2_d2)

    def get_price2_d2(self, obj):
        if obj.group.product_type == 'G':
            return 0
        return float(obj.price2_d2) if obj.price2_d2 > 0 else float(obj.price1_d2)

    def get_is_discounted(self, obj):
        return obj.group.is_discounted

    def get_is_unlimited(self, obj):
        return obj.group.is_unlimited

    def get_type(self, obj):
        return obj.group.product_type

    def get_group_name(self, obj):
        return obj.group.name

    def get_shop_stock(self, item):
        try:
            shop_id = self.context['request'].session.get('shop_id', 1)
        except Exception as e:
            shop_id = 1
        stock_record = ShopStock.objects.filter(product=item, shop_id=shop_id).first()
        if stock_record is None:
            return 0
        return stock_record.in_stock

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        return super().__init__(*args, **kwargs)

    class Meta:
        model = Product
        fields = ['id', 'sku', 'shop_stock', 'group_name', 'group_id', 'stock_only',
                  'price1', 'service_id',
                  'price2', 'type',
                  'price1_d', 'price2_d',
                  'price1_d2', 'price2_d2',
                  'is_active', 'is_discounted', 'is_unlimited']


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
        fields = ['id', 'name', 'is_internal', 'is_active', 'product_type', 'percent', 'is_discounted', 'is_unlimited']


class KeyTypeEditSerializer(serializers.ModelSerializer):
    class Meta:
        model = KeyType
        fields = ['id', 'name', 'is_active', 'product_type', 'percent', 'is_discounted', 'is_unlimited']


class ShopSerializer(serializers.ModelSerializer):
    city_name = serializers.SerializerMethodField()
    is_capital = serializers.SerializerMethodField()
    city_id = serializers.IntegerField()

    def get_city_name(self, obj):
        try:
            return obj.city.name
        except AttributeError:
            return

    def get_is_capital(self, obj):
        try:
            return obj.city.is_capital
        except AttributeError:
            return

    class Meta:
        model = Shop
        fields = ['id', 'name', 'phone', 'time_on', 'time_off', 'city_id', 'sort', 'city_name',
                  'show_report', 'is_capital', 'schedule']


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
        return (Decimal(obj.total1) + Decimal(obj.total2)) / obj.quantity

    def get_waste_qty(self, obj):
        if hasattr(obj, 'waste_qty'):
            return obj.waste_qty
        return

    def get_back_qty(self, obj):
        if hasattr(obj, 'back_qty'):
            return obj.back_qty
        return

    def get_user(self, obj):
        if obj.user is not None:
            return {'id': obj.user.id, 'username': obj.user.username}
        else:
            return {'id': False, 'username': 'Не найден'}

    def get_name(self, obj):
        return obj.product.sku

    def get_type(self, obj):
        return obj.product.group.product_type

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
            return obj.request.user.username
        except AttributeError:
            return None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Получаем значение is_stock из контекста
        is_stock = self.context.get('is_stock')
        stock_only = data['item']['stock_only']
        # Если фильтрация по is_stock задана, проверяем соответствие
        _do = is_stock != stock_only
        if is_stock:
            if _do:
                return None  # Пропускаем этот элемент
        elif is_stock is False:
            if _do:
                return None  # Пропускаем этот элемент
        return data

    class Meta:
        fields = ['id', 'item', 'qty', 'accepted_qty', 'comment', 'user_name']
        model = ProductRequestItem


class ProductsRequestSerializer(serializers.ModelSerializer):
    items = ProductsRequestItemSerializer(many=True)
    user = UserCreateSerializer()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Фильтруем items по is_stock
        is_stock = self.context.get('is_stock')
        if is_stock is not None:
            data['items'] = [item for item in data['items'] if item is not None]
        return data

    class Meta:
        model = ProductRequest
        fields = ['id', 'ts', 'user', 'items', 'is_received', 'user_id', 'document_id']


class ShopUserAssignSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()

    def get_user(self, obj):
        return {
            'id': obj.user.id,
            'username': obj.user.username,
            'phone': obj.user.phone
        }

    class Meta:
        model = ShopUserAssign
        fields = ['user_id', 'shop_id', 'date', 'user']


class AuthLogSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    login_time = serializers.SerializerMethodField()
    logout_time = serializers.SerializerMethodField()

    def get_user(self, obj):
        return {
            'id': obj.user.id,
            'username': obj.user.username
        }

    def get_login_time(self, obj):
        return localtime(obj.login_ts).strftime("%H:%M:%S") if obj.login_ts else None

    def get_logout_time(self, obj):
        return localtime(obj.logout_ts).strftime("%H:%M:%S") if obj.logout_ts else None

    class Meta:
        model = AuthLog
        fields = ['user', 'login_ts', 'logout_ts', 'login_time', 'logout_time']


def get_delta(obj: dict):
    login_data = obj.get('login_data', None)
    if login_data is None:
        return timedelta(seconds=-1e6)
    login_ts = login_data.get('login_ts')
    if login_ts is None:
        return timedelta(seconds=-1e6)
    date = datetime.fromisoformat(login_ts)
    time_on = obj.get('time_on')
    expected_ts = datetime(year=date.year, month=date.month,
                           day=date.day, hour=time_on.hour, minute=time_on.minute,
                           second=time_on.second, tzinfo=date.tzinfo)
    return expected_ts - date


class ShopControlSerializer(serializers.ModelSerializer):
    assigned = serializers.SerializerMethodField()
    login_data = serializers.SerializerMethodField()
    delta = serializers.SerializerMethodField()
    is_capital = serializers.SerializerMethodField()

    def get_is_capital(self, obj):
        try:
            return obj.city.is_capital
        except AttributeError:
            return

    def get_assigned(self, obj):
        assign_x = self.context.get('assign_x', {})
        assignment = assign_x.get(obj.id)
        if assignment:
            return ShopUserAssignSerializer(assignment).data['user']
        return None

    def get_login_data(self, obj):
        login_x = self.context.get('login_x', {})
        auth_log = login_x.get(obj.id)
        if auth_log:
            return AuthLogSerializer(auth_log).data
        return None

    def get_delta(self, obj):
        assigned = self.get_assigned(obj)
        login_data = self.get_login_data(obj)

        d = {
            'id': obj.id,
            'sort': obj.sort,
            'city_id': obj.city_id,
            'name': obj.name,
            'time_on': obj.time_on,
            'assigned': assigned,
            'login_data': login_data
        }
        return get_delta(d)

    class Meta:
        model = Shop
        fields = ['id', 'sort', 'city_id', 'name', 'time_on', 'assigned', 'login_data', 'delta', 'is_capital']


class UserSerializer(serializers.ModelSerializer):
    gids = serializers.SerializerMethodField('get_gids')
    shops = serializers.SerializerMethodField('get_shops')
    is_capital = serializers.SerializerMethodField()
    cities = serializers.SerializerMethodField('get_cities')
    assign = serializers.SerializerMethodField('get_assign')

    def get_cities(self, obj):
        res = []
        for x in obj.shops.all():
            if x.city_id is not None:
                res.append(x.city_id)
            return res

    def get_shops(self, obj):
        res = []
        for x in obj.shops.all():
            if x.id > 0:
                res.append(x.id)
        return res

    def get_gids(self, obj):
        return obj.get_gids()

    def get_is_capital(self, obj):
        try:
            return obj.city.is_capital
        except AttributeError:
            return

    def get_assign(self, obj):
        date_from = self.context.get('date_from')
        date_to = self.context.get('date_to')

        if date_from is None or date_to is None:
            return []

        # Получаем все назначения пользователя в диапазоне дат
        assigns = obj.shopuserassign_set.filter(date__gte=date_from, date__lte=date_to)
        assign_dict = {assign.date.strftime('%Y-%m-%d'): assign for assign in assigns}

        # Создаем записи для всех дат в диапазоне
        result = []
        current_date = date_from
        while current_date <= date_to:
            date_str = current_date.strftime('%Y-%m-%d')
            if date_str in assign_dict:
                # Если есть назначение на эту дату, добавляем его
                assign = assign_dict[date_str]
                result.append({'shop_id': assign.shop_id, 'date': date_str, 'user_id': obj.id})
            else:
                # Если нет назначения, добавляем пустую запись
                result.append({'shop_id': None, 'date': date_str, 'user_id': obj.id})
            current_date += timedelta(days=1)

        return result

    class Meta:
        model = User
        fields = ['id', 'username', 'gids', 'shops', 'is_active', 'groups', 'sort', 'sort_schedule', 'show_report',
                  'phone', 'cities', 'is_visible', 'position', 'city', 'is_capital', 'assign', 'clear_sessions']


class UserUpdateSerializer(serializers.ModelSerializer):
    def update(self, instance, validated_data):
        print(self.initial_data)
        res = super().update(instance, validated_data)
        qs = Shop.objects.filter(id__in=self.initial_data['shops'])
        instance.shops.set(qs)
        return res

    class Meta:
        model = User
        fields = ['id', 'username', 'phone', 'is_active', 'shops', 'show_report', 'city', 'position']


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'name', ]


class SupplierOrderSerializer(serializers.ModelSerializer):
    supplier = SupplierSerializer()

    class Meta:
        model = SupplierOrder
        fields = ['id', 'ts', 'supplier']


class ProductRequestDocumentSerializer(serializers.ModelSerializer):
    product_requests = ProductsRequestSerializer(many=True)
    accepted_by = UserSerializer()
    can_edit_qty = serializers.SerializerMethodField('get_can_edit_qty')
    can_edit_accepted_qty = serializers.SerializerMethodField('get_can_edit_accepted_qty')
    shop = ShopSerializer()
    supplier_orders = SupplierOrderSerializer(many=True)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        is_stock = self.context.get('is_stock')

        if is_stock is not None:
            # Фильтруем product_requests и их items
            filtered_requests = []
            for pr in data['product_requests']:
                # Фильтруем items в каждом product_request
                filtered_items = [item for item in pr['items'] if item is not None]
                if filtered_items:  # Если остались items после фильтрации
                    pr['items'] = filtered_items
                    filtered_requests.append(pr)

            # Оставляем только product_requests с items
            data['product_requests'] = filtered_requests

        # Возвращаем None, если документ стал пустым после фильтрации
        if not data['product_requests']:
            return None

        return data

    def get_can_edit_qty(self, obj):
        # Оприходован
        if obj.accepted_at is not None or obj.is_sent:
            return

        request = self.context['request']
        # Не админ и не своя мастерская
        if int(obj.shop_id) != int(self.context['shop_id']) and 1 not in request.user.get_gids():
            return False
        sunday = now() + timedelta(days=(6 - now().date().weekday()) % 7)
        sunday = sunday.replace(hour=19, minute=15, second=0, microsecond=0)
        # Запрос пошел в обработку
        if obj.ts > sunday and 1 not in request.user.get_gids():
            return False

        return True

    def get_can_edit_accepted_qty(self, obj):
        # Оприходован
        if obj.accepted_at is not None:
            return False

        sunday = now() + timedelta(days=(6 - now().date().weekday()) % 7)
        sunday = sunday.replace(hour=19, minute=15, second=0, microsecond=0)
        # Еще заполняется
        # print(obj.ts, sunday, obj.ts < sunday)
        if not obj.is_sent and obj.ts < sunday:
            return False
        request = self.context['request']
        shop_id = self.context['shop_id']
        if int(shop_id) == int(obj.shop_id) or 1 in request.user.get_gids():
            return True
        return False

    class Meta:
        model = ProductRequestDocument
        fields = ['id', 'shop', 'product_requests', 'accepted_by', 'accepted_at', 'ts',
                  'can_edit_qty', 'can_edit_accepted_qty', 'is_sent', 'supplier_orders', 'is_equipped']


class ProductRequestDoxSerializer(serializers.ModelSerializer):
    def get_product_requests(self, obj):
        return []

    def get_items(self, obj):
        return []

    class Meta:
        model = ProductRequestDocument
        fields = ['id', 'shop_id', 'product_requests', 'accepted_by', 'accepted_at', 'is_sent', 'is_equipped']


class ProductAcceptSerializer(serializers.ModelSerializer):
    product = ProductSerializer()

    class Meta:
        fields = ['id', 'shop_id', 'user_id', 'product', 'ts']
        model = ProductAccept


class PositionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Position
        fields = ['id', 'name']


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['name', 'ordering', 'id', 'is_capital']


class SupplierOrderItemSerializer(serializers.ModelSerializer):
    qty = serializers.IntegerField(min_value=1)
    item = ProductSerializer(read_only=True)
    item_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='item',
        write_only=True
    )

    class Meta:
        model = SupplierOrderItem
        fields = ['id', 'item', 'item_id', 'qty', 'note']


class SupplierOrderAcceptSerializer(serializers.ModelSerializer):
    accepted_by = serializers.StringRelatedField()

    class Meta:
        model = SupplierOrderAccept
        fields = ['id', 'ts', 'accepted_by']


class SupplierOrderSerializer(serializers.ModelSerializer):
    items = SupplierOrderItemSerializer(many=True, source='supplierorderitem_set', partial=True)
    accept = SupplierOrderAcceptSerializer(read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.context.get('request') and self.context['request'].method in ['PUT', 'PATCH']:
            # Делаем ts необязательным при обновлении
            self.fields['ts'].required = False

    class Meta:
        model = SupplierOrder
        fields = ['id', 'supplier', 'supplier_name', 'ts', 'confirmed', 'filename', 'items', 'accept', 'is_received']

    def create(self, validated_data):
        items_data = validated_data.pop('supplierorderitem_set', [])
        order = SupplierOrder.objects.create(**validated_data)

        for item_data in items_data:
            SupplierOrderItem.objects.create(order=order, **item_data)

        return order

    def update(self, instance, validated_data):
        items_data = validated_data.pop('supplierorderitem_set', [])

        # Обновляем основные поля заказа
        instance.supplier = validated_data.get('supplier', instance.supplier)
        instance.confirmed = validated_data.get('confirmed', instance.confirmed)
        instance.filename = validated_data.get('filename', instance.filename)
        instance.save()

        # Обрабатываем элементы заказа
        existing_items = instance.supplierorderitem_set.all()
        existing_items_ids = [item.id for item in existing_items]
        received_items_ids = []

        for item_data in items_data:
            if 'id' in item_data:
                # Обновляем существующий элемент
                item = existing_items.get(id=item_data['id'])
                item.item = item_data.get('item', item.item)
                item.qty = item_data.get('qty', item.qty)
                item.save()
                received_items_ids.append(item.id)
            else:
                # Создаем новый элемент
                SupplierOrderItem.objects.create(order=instance, **item_data)

        # Удаляем элементы, которых нет в полученных данных
        for item_id in existing_items_ids:
            if item_id not in received_items_ids:
                SupplierOrderItem.objects.filter(id=item_id).delete()

        return instance
