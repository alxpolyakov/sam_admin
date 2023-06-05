from django.contrib import admin
from .models import User, Firm, Position, Shop, KeyType, Product, ProductPrice
from django.contrib.auth.admin import UserAdmin
# Register your models here.


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Firm)
class FirmAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", 'phone', 'position',  "is_staff")
    list_editable = ['phone', 'position']
    list_filter = ['position']


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'city', 'phone', 'time_on', 'time_off']
    list_editable = ['name', 'city', 'phone', 'time_on', 'time_off']


@admin.register(KeyType)
class KeyTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_active', 'percent',)
    list_editable = ('name', 'is_active', 'percent',)


class ProductPriceInline(admin.TabularInline):
    model = ProductPrice


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'is_active', 'stock_qty', 'stock_reserve', 'stock_only')
    inlines = [ProductPriceInline]
