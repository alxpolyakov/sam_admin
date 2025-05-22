from django.db import models
from django.utils.timezone import now
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from .constants import PRODUCT_TYPE_CHOICES, GOOD, SERVICE


class Firm(models.Model):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Компания'
        verbose_name_plural = 'Компании'


class Position(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Должность'
        verbose_name_plural = 'Должности'


class MyValidator(UnicodeUsernameValidator):
    regex = r'^[\w.@+\- ]+$'


class User(AbstractUser):
    username_validator = MyValidator()

    firm = models.ForeignKey(Firm, null=True, on_delete=models.SET_NULL)
    edit_keys = models.BooleanField(default=False)
    sort = models.PositiveSmallIntegerField(default=0)
    sort_schedule = models.PositiveSmallIntegerField(null=True)
    show_report = models.BooleanField(default=True)
    can_work_minsk = models.BooleanField(default=False, verbose_name='Минск')
    can_work_region = models.BooleanField(default=False, verbose_name='Регионы')
    position = models.ForeignKey(Position, null=True, on_delete=models.SET_NULL)
    is_visible = models.BooleanField(default=True)
    phone = models.CharField(max_length=255)
    shops = models.ManyToManyField('Shop', through='UserShops')
    city = models.ForeignKey('City', null=True, on_delete=models.SET_NULL)
    username = models.CharField(
        "Username",
        max_length=150,
        unique=True,
        help_text="Required. 150 characters or fewer. Letters, and digits only.",
        # customize the above string as you want
        validators=[username_validator],
        error_messages={
            'unique': "A user with that username already exists.",
        },
    )
    clear_sessions = models.BooleanField(default=True)

    def get_gids(self):
        return list(self.groups.values_list('id', flat=True))

    def get_group_names(self):
        return list(self.groups.values_list('name', flat=True))

    def get_full_name(self):
        """
        Return the first_name plus the last_name, with a space in between.
        """
        full_name = "%s %s" % (self.first_name, self.last_name)
        return full_name.strip()

    def get_short_name(self):
        """Return the short name for the user."""
        return self.first_name


class UserShops(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop = models.ForeignKey('Shop', on_delete=models.CASCADE)

    class Meta:
        db_table = 'app_user_shops'


class AuthLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop = models.ForeignKey('Shop', on_delete=models.CASCADE)
    logout_ts = models.DateTimeField(null=True)
    login_ts = models.DateTimeField(null=True)


class City(models.Model):
    name = models.CharField(max_length=255)
    is_capital = models.BooleanField(default=False)
    ordering = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ('ordering', 'is_capital', 'name')
        verbose_name = 'Город'
        verbose_name_plural = 'Города'


class Shop(models.Model):
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=200, null=True, blank=True)
    sort = models.PositiveSmallIntegerField(default=0)
    sort_orders = models.PositiveSmallIntegerField(default=0)
    time_on = models.TimeField(null=True, blank=True)
    time_off = models.TimeField(null=True, blank=True)
    firm = models.ForeignKey('Firm', null=True, on_delete=models.CASCADE, blank=True)

    workers = models.ManyToManyField('User', through='UserShopAssign')

    products = models.ManyToManyField('Product', through='ShopStock',
                                      related_name='stock_by_shop')
    show_report = models.BooleanField(default=True)
    schedule = models.BooleanField(default=True)

    def __str__(self):
        return '%s - %s' % (self.id, self.name,)

    class Meta:
        verbose_name = 'Магазин'
        verbose_name_plural = 'Магазины'
        ordering = ['sort']


class KeyType(models.Model):
    name = models.CharField(max_length=255, unique=True)
    is_active = models.BooleanField(default=True)
    percent = models.PositiveSmallIntegerField(default=0)
    is_internal = models.BooleanField(default=False)
    product_type = models.CharField(max_length=2, null=True, blank=True, choices=PRODUCT_TYPE_CHOICES)
    ordering = models.PositiveSmallIntegerField(default=0)
    is_discounted = models.BooleanField(default=True)
    is_unlimited = models.BooleanField(default=False)

    def save(
            self, force_insert=False, force_update=False, using=None, update_fields=None
    ):
        super().save(force_insert=force_insert, force_update=force_update, using=using, update_fields=update_fields)
        Product.objects.filter(group=self).update(type=self.product_type)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Тип ключей'
        verbose_name_plural = 'Типы ключей'


class UserShopAssign(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    date = models.DateField()

    class Meta:
        unique_together = ['user', 'date']


class ShopPassword(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, null=True)
    password = models.CharField(max_length=32)
    date = models.DateField()

    class Meta:
        unique_together = ['shop', 'date']


class Supplier(models.Model):
    name = models.CharField(max_length=255, unique=True)
    email = models.EmailField(null=True, blank=True)
    send_email = models.BooleanField(default=False)
    phone = models.CharField(null=True, blank=True, max_length=255)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Поставщик'
        verbose_name_plural = 'Поставщики'


class Product(models.Model):
    group = models.ForeignKey(KeyType, verbose_name="Группа", on_delete=models.CASCADE,
                              related_name='products')
    service_id = models.PositiveIntegerField(null=True, blank=True, unique=True)
    suppliers = models.ManyToManyField(Supplier, blank=True, related_name='products')
    sku = models.CharField(max_length=255, verbose_name='Артикул')
    is_active = models.BooleanField(default=False, verbose_name="Активен")
    stock_qty = models.IntegerField(null=True)
    stock_reserve = models.IntegerField(null=True)
    stock_only = models.BooleanField(default=False)
    price1 = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True,
                                 verbose_name="Цена1")
    price2 = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True,
                                 verbose_name="Цена2")
    price1_d = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True,
                                   verbose_name="Цена1 скидка")
    price2_d = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True,
                                   verbose_name="Цена2 скидка")
    price1_d2 = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True,
                                    verbose_name="Цена1 скидка2")
    price2_d2 = models.DecimalField(max_digits=10, decimal_places=2, default=0, blank=True,
                                    verbose_name="Цена2 скидка2")
    prices = models.JSONField(null=True, blank=True)
    type = models.CharField(max_length=1, db_index=True,
                            choices=PRODUCT_TYPE_CHOICES, default=GOOD)
    worker_percent = models.PositiveSmallIntegerField(null=True, verbose_name="% сотрудника")

    def __str__(self):
        return self.sku


STANDARD_PRICE = 'S'
DISCOUNT_PRICE = 'D'
DISCOUNT2_PRICE = 'D2'

PRICE_TYPE_CHOICES = (
    (STANDARD_PRICE, 'Стандарт',),
    (DISCOUNT_PRICE, 'Скидка',),
    (DISCOUNT2_PRICE, 'Скидка2'),
)


class ProductPrice(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='db_prices')
    type = models.CharField(max_length=3, choices=PRICE_TYPE_CHOICES)
    price = models.DecimalField(decimal_places=2, max_digits=10)

    class Meta:
        unique_together = ('product', 'type',)


class ShopStock(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='shop_stock')
    in_stock = models.IntegerField()

    class Meta:
        unique_together = ('shop', 'product',)


class OrgClient(models.Model):
    code_1c = models.IntegerField()
    name = models.CharField(max_length=511)
    unp = models.CharField(max_length=32)
    address_legal = models.CharField(max_length=255, blank=True, null=True)
    address_postal = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=511)
    email = models.CharField(max_length=255)


CACHE = 'N'
BANK = 'B'
CARD = 'K'

PAYMENT_TYPE_CHOICES = (
    (CACHE, 'Нал',),
    (BANK, 'Безнал',),
    (CARD, 'Карта',),
)


class Order(models.Model):
    client = models.ForeignKey(OrgClient, null=True, on_delete=models.SET_NULL)
    payment_type = models.CharField(max_length=1, choices=PAYMENT_TYPE_CHOICES)
    ts = models.DateTimeField(default=now)
    total1 = models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Реализация')
    total2 = models.DecimalField(decimal_places=2, max_digits=10, default=0, verbose_name='Услуга')
    shop = models.ForeignKey(Shop, on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True)
    price_type = models.CharField(max_length=2, choices=PRICE_TYPE_CHOICES, default=STANDARD_PRICE)
    price1 = models.DecimalField(decimal_places=2, max_digits=10, null=True)
    price2 = models.DecimalField(decimal_places=2, max_digits=10, default=0)
    quantity = models.PositiveIntegerField(default=1)
    worker_sub_total = models.DecimalField(decimal_places=2, max_digits=10, null=True)
    waste_back_id = models.BigIntegerField(null=True)

    # status = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'


class ShopUserAssign(models.Model):
    shop = models.ForeignKey(Shop, verbose_name='Магазин', on_delete=models.CASCADE)
    user = models.ForeignKey(User, verbose_name="Пользователь", on_delete=models.CASCADE)
    date = models.DateField(verbose_name="Дата")

    class Meta:
        unique_together = ['shop', 'user', 'date']


class ProductRequest(models.Model):
    shop = models.ForeignKey('Shop', on_delete=models.SET_NULL, null=True)
    user = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    ts = models.DateTimeField(default=now)
    is_created = models.BooleanField(default=False)
    mail_log = models.TextField(null=True)
    is_received = models.BooleanField(default=False)
    document = models.ForeignKey('ProductRequestDocument', null=True, on_delete=models.SET_NULL,
                                 related_name='product_requests')
    # items = models.ManyToManyField(Product, blank=True, through='ProductRequestItem')


class ProductRequestItem(models.Model):
    request = models.ForeignKey(ProductRequest, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Product, on_delete=models.CASCADE)
    qty = models.IntegerField(default=0, verbose_name="")
    sent_qty = models.IntegerField(null=True, verbose_name="")
    accepted_qty = models.IntegerField(null=True, verbose_name="")
    comment = models.TextField(null=True)
    is_sent_to_shop = models.BooleanField(default=False, verbose_name='Отправлена в магазин')
    is_processed = models.BooleanField(default=False, verbose_name="Скомплектована")
    supplier_notified = models.BooleanField(default=False, verbose_name="Отправлена поставщику")
    is_received = models.BooleanField(default=False, verbose_name='Оприходована в магазине')
    document = models.ForeignKey('ProductRequestDocument', null=True, blank=True,
                                 related_name='items', on_delete=models.SET_NULL)
    is_sent_to_supplier = models.BooleanField(default=False)
    is_sent_from_storage = models.BooleanField(default=False)

    class Meta:
        ordering = ['item__group__name', 'item__sku']


class ProductRequestDocument(models.Model):
    ts = models.DateTimeField()

    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, verbose_name="Мастерская")
    accepted_by = models.ForeignKey(User, null=True, on_delete=models.SET_NULL,
                                    related_name='acceptor', verbose_name="Принял")
    accepted_at = models.DateTimeField(null=True, verbose_name='Дата получения')
    is_sent = models.BooleanField(default=False, verbose_name='Отправлен в мастерскую')
    is_equipped = models.BooleanField(default=False)
    supplier_orders = models.ManyToManyField('SupplierOrder')


class SupplierNotification(models.Model):
    supplier_order = models.ForeignKey('SupplierOrder', on_delete=models.CASCADE, related_name='notifications',
                                       null=True)
    ts = models.DateTimeField(auto_created=True)
    smtp_error = models.TextField(blank=True, null=True)


class Waste(models.Model):
    ts = models.DateTimeField(default=now)
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, null=True,
        related_name='waste'
    )
    source_order = models.ForeignKey(  # Новая связь с исходным ордером
        Order, on_delete=models.CASCADE, null=True,
        related_name='related_waste_operations',
        verbose_name="Исходный заказ"
    )
    waste_qty = models.PositiveSmallIntegerField(default=0)
    back_qty = models.PositiveSmallIntegerField(default=0)
    total1 = models.DecimalField(decimal_places=2, max_digits=10, default=0)
    total2 = models.DecimalField(decimal_places=2, max_digits=10, default=0)
    worker_pen = models.DecimalField(decimal_places=2, max_digits=10, default=0)


class ProductAccept(models.Model):
    shop = models.ForeignKey(Shop, null=True, on_delete=models.SET_NULL)
    user = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    product = models.ForeignKey(Product, null=True, on_delete=models.SET_NULL)
    qty = models.IntegerField()
    ts = models.DateTimeField()


class SupplierOrder(models.Model):
    supplier = models.ForeignKey(Supplier, blank=True, null=True, on_delete=models.SET_NULL)
    ts = models.DateTimeField(auto_created=True)
    confirmed = models.BooleanField(default=False)
    filename = models.CharField(max_length=255, blank=True, null=True)
    is_received = models.BooleanField(default=False)
    received_at = models.DateTimeField(null=True)


class SupplierOrderItem(models.Model):
    order = models.ForeignKey(SupplierOrder, on_delete=models.CASCADE)
    item = models.ForeignKey('Product', on_delete=models.CASCADE)
    qty = models.PositiveIntegerField()
    note = models.CharField(max_length=255, blank=True, null=True)


class SupplierOrderAccept(models.Model):
    order = models.OneToOneField(SupplierOrder, on_delete=models.CASCADE, related_name='accept')
    ts = models.DateTimeField(auto_created=True)
    accepted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)


'''
CREATE USER 'runion'@'localhost' IDENTIFIED BY 'Qwerty...123';
'''
