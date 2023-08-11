from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType, Product
from django.db.models import Max
from openpyxl import load_workbook
import os
from django.conf import settings


class Command(BaseCommand):
    def handle(self, *args, **options):
        fn = os.path.join(settings.BASE_DIR, 'Номенклатура услуги-продажа.xlsx')
        out = open(os.path.join(settings.BASE_DIR, 'ne_naideno.txt'), 'w')
        out2 = open(os.path.join(settings.BASE_DIR, 'bolee_dvuh.txt'), 'w')
        wb = load_workbook(fn)
        ws = wb.worksheets[0]
        c = 0
        for r in ws.rows:
            c += 1
            if c == 1:
                continue
            pd_name = str(r[2].value).strip()
            g_name = str(r[1].value).strip()
            if not r[3] or not r[4]:
                continue
            if '+' in '%s' % (r[3].value, ) or '+' in '%s' % (r[4].value,):
                try:
                    product = Product.objects.get(sku=pd_name, group__name=g_name)
                except Product.DoesNotExist:
                    out.write('%s\t%s\r\n' % (g_name, pd_name,))
                    continue
                except Product.MultipleObjectsReturned:
                    out2.write('%s\t%s\r\n' % (g_name, pd_name,))
                price = product.price1 + product.price2
                price_d = product.price1_d + product.price2_d
                price_d2 = product.price1_d2 + product.price2_d2

                if '+' in '%s' % (r[3].value, ) :
                    product.price1 = price
                    product.price1_d = price_d
                    product.price1_d2 = price_d2
                elif '+' in '%s' % (r[4].value,):
                    product.price2 = price
                    product.price2_d = price_d
                    product.price2_d2 = price_d2
                product.save()
        out.close()
        out2.close()










