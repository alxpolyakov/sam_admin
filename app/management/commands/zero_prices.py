from django.core.management.base import BaseCommand
from ...models import Product
from django.db.models import F


class Command(BaseCommand):
    def handle(self, *args, **options):
        Product.objects.filter(price1__gt=0, price1_d=0).update(price1_d=F('price1'))
        Product.objects.filter(price1__gt=0, price1_d2=0).update(price1_d2=F('price1_d'))
        Product.objects.filter(price2__gt=0, price2_d=0).update(price2_d=F('price2'))
        Product.objects.filter(price2__gt=0, price2_d2=0).update(price2_d2=F('price2_d'))
