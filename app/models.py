from django.db import models

from django.contrib.auth.models import AbstractUser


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


class User(AbstractUser):
    firm = models.ForeignKey(Firm, null=True, on_delete=models.SET_NULL)
    edit_keys = models.BooleanField(default=False)
    sort = models.PositiveSmallIntegerField(default=0)
    sort_sheet = models.PositiveSmallIntegerField(default=0)
    can_work_minsk = models.BooleanField(default=False, verbose_name='Минск')
    can_work_region = models.BooleanField(default=False, verbose_name='Регионы')
    position = models.ForeignKey(Position, null=True, on_delete=models.SET_NULL)
    phone = models.CharField(max_length=255)

    def get_full_name(self):
        """
        Return the first_name plus the last_name, with a space in between.
        """
        full_name = "%s %s" % (self.first_name, self.last_name)
        return full_name.strip()

    def get_short_name(self):
        """Return the short name for the user."""
        return self.first_name


class City(models.Model):
    name = models.CharField(max_length=255)
    is_capital = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ('is_capital', 'name')
        verbose_name = 'Город'
        verbose_name_plural = 'Города'


class Shop(models.Model):
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=200)
    sort = models.PositiveSmallIntegerField(default=0)
    sort_orders = models.PositiveSmallIntegerField(default=0)
    time_on = models.TimeField()
    time_off = models.TimeField()

    workers = models.ManyToManyField('User', through='UserShopAssign')

    products = models.ManyToManyField('Product', through='ShopStock',
                                      related_name='stock_by_shop')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Магазин'
        verbose_name_plural = 'Магазины'


class KeyType(models.Model):
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    percent = models.PositiveSmallIntegerField(default=0)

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
        unique_together = ['user', 'shop', 'date']


class ShopPassword(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    password = models.CharField(max_length=32)
    date = models.DateField()

    class Meta:
        unique_together = ['shop', 'date']


class Product(models.Model):
    group = models.ForeignKey(KeyType, verbose_name="Группа", on_delete=models.CASCADE,
                              related_name='products')
    sku = models.CharField(max_length=255, verbose_name='Артикул')
    is_active = models.BooleanField(default=False, verbose_name="Активен")
    stock_qty = models.PositiveSmallIntegerField(null=True)
    stock_reserve = models.PositiveSmallIntegerField(null=True)
    stock_only = models.BooleanField(default=False)


PRICE_TYPE_CHOICES = (
    ('S', 'Стандарт',),
    ('D', 'Скидка',),
    ('D2', 'Скидка2'),
)


class ProductPrice(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    type = models.CharField(max_length=3, choices=PRICE_TYPE_CHOICES)
    price = models.DecimalField(decimal_places=2, max_digits=10)

    class Meta:
        unique_together = ('product', 'type',)


class ShopStock(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    in_stock = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ('shop', 'product',)
