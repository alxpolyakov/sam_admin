from django.contrib import admin
from .models import User, Firm, Position, Shop, KeyType, Product, ProductPrice, Order, OrderItem, OrgClient
from .models import PRICE_TYPE_CHOICES, City
from django.contrib.auth.admin import UserAdmin
from django import forms
from django.db.models import Count
from django.contrib.auth.forms import UserChangeForm
from django.utils.translation import gettext_lazy as _
# Register your models here.


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Firm)
class FirmAdmin(admin.ModelAdmin):
    list_display = ['name']


class CustomUserChangeForm(UserChangeForm):
    shops = forms.ModelMultipleChoiceField(widget=forms.CheckboxSelectMultiple,
                                           queryset=Shop.objects.all(),
                                           label='Доступные мастерские')


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", 'phone', 'position',  "is_staff", 'get_shops')
    list_editable = ['phone', 'position']
    list_filter = ['position']
    # form = CustomUserChangeForm

    def get_fieldsets(self, request, obj=None):
        fs = list(self.fieldsets)
        res = (
            fs[0],
            fs[1],
            ('Работа', {'fields': ('shops',)},),
            fs[2],
            fs[3]
        )
        return res

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name", "email")}),
        # ('Работа', {'fields': ('shops',)},),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.prefetch_related('shops')

    def get_shops(self, obj):
        return obj.shops.count()


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'city', 'phone', 'time_on', 'time_off']
    list_editable = ['name', 'city', 'phone', 'time_on', 'time_off']


@admin.register(KeyType)
class KeyTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_active', 'percent', 'np')
    list_editable = ('name', 'is_active', 'percent',)

    def np(self, obj):
        return obj.np

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(np=Count('products'))


class ProductPriceInline(admin.TabularInline):
    model = ProductPrice


class ProductAdminForm(forms.ModelForm):
    class Meta:
        exclude = ['prices', 'service_id']
        model = Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'is_active', 'stock_qty',
                    'type', 'worker_percent',
                    'stock_reserve', 'stock_only')
    list_filter = ['is_active', 'stock_only', 'type']
    # inlines = [ProductPriceInline]
    form = ProductAdminForm

    def save_related(self, request, form, formsets, change):
        res = super().save_related(request, form, formsets, change)
        print(form.instance, change)
        _val = {}
        keys = list(dict(PRICE_TYPE_CHOICES).keys())
        for x in form.instance.db_prices.all():
            _val[x.type] = str(x.price)
        val = {k: _val.get(k, None) for k in keys}

        form.instance.prices = val
        form.instance.save()
        return res


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    exclude = ['db_price']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['shop', 'user', 'total1', 'total2', 'ts', 'id']
    list_filter = ['shop', 'user']
    inlines = [OrderItemInline]


@admin.register(OrgClient)
class OrgClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'unp', ]


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name', 'ordering', 'id']
    list_editable = ['ordering']


