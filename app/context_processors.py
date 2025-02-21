from .models import Shop, KeyType, Product, City, User
from .serializers import ShopSerializer, KeyTypeSerializer, ProductSerializer, UserSerializer
import json
from .forms import ShopSelectForm
from django.utils.timezone import now
from django.db.models import Count, Q, Sum


def common_datas(request):
    shops_qs = Shop.objects.filter(id__gt=0).order_by('sort')
    shops_ser = ShopSerializer(shops_qs, many=True)

    first_shop = Shop.objects.first()
    if first_shop:
        first_shop_id = first_shop.id
    else:
        first_shop_id = None

    current_shop_id = request.session.get('shop_id', first_shop_id)
    if current_shop_id is None:
        current_shop_id = first_shop_id

    current_shop = Shop.objects.get(id=current_shop_id)
    current_shop_ser = ShopSerializer(instance=current_shop)
    key_types_qs = KeyType.objects.order_by('ordering', 'name')
    key_types_ser = KeyTypeSerializer(key_types_qs, many=True,
                                      context=dict(request=request, shop=current_shop))
    # products_qs = Product.objects.filter(is_active=True).annotate(
    #     shop_qty=Sum('shop_stock__in_stock', filter=Q(shop_stock__shop_id=current_shop.id))
    # ).filter(shop_qty__gt=0)
    # products_ser = ProductSerializer(products_qs, many=True, context={'request': request})

    # all_products_qs = Product.objects.filter(is_active=True).annotate(
    #     shop_qty=Count('shopstock__in_stock', filter=Q(shopstock__shop_id=current_shop.id))
    # )
    # all_products_ser = ProductSerializer(all_products_qs, many=True, context={'request': request})
    shop_form = ShopSelectForm(initial={'shop': current_shop})
    cities = list(City.objects.values('id', 'name', 'ordering'))
    user_ser = UserSerializer(instance=request.user)
    try:
        user_data = json.loads(json.dumps(user_ser.data))
    except AttributeError:
        user_data = {'id': 0, 'gids': [], 'username': None}
    for x in cities:
        x['active'] = True
    users = User.objects.order_by('username').distinct()
    users_ser = UserSerializer(users, many=True)

    current_shop = json.loads(json.dumps(current_shop_ser.data))
    shops = json.loads(json.dumps(shops_ser.data))
    key_types = json.loads(json.dumps(key_types_ser.data))
    users = json.dumps(users_ser.data, ensure_ascii=False)


    return {
        'current_shop': current_shop,
        'shops': shops,
        'key_types': key_types,
        # 'shop_products': json.loads(json.dumps(products_ser.data, default=str)),
        'all_products': [],
        'shop': current_shop,
        'shop_form': shop_form,
        'cities': cities,
        'user_data': user_data,
        'weekday': now().weekday(),
        'users': users,
    }



