from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType, Product
from django.db.models import Max
from openpyxl import load_workbook
from openpyxl.workbook import Workbook
import os
from django.conf import settings


class Command(BaseCommand):
    def handle(self, *args, **options):
        fn = os.path.join(settings.BASE_DIR, 'Номенклатура услуги-продажа.xlsx')
        wb = load_workbook(fn)
        ws = wb.worksheets[0]
        c = 0
        pids = list(Product.objects.values_list('id', flat=True))
        _out_wb = Workbook()
        out_ws = _out_wb.active
        _headers = [
            'ID',
            'Группа',
            "Артикул",
            "Касса",
            "Активен",
            "Нулевая цена",
            "Не найден",
            "Присутствует дважды",
            "Нет в документе"
        ]
        out_ws.append(_headers)

        for r in ws.rows:
            c += 1
            if c == 1:
                continue
            pd_name = str(r[2].value).strip()
            g_name = str(r[1].value).strip()
            _cache = None
            _active = None
            zero_price = None
            try:
                product = Product.objects.select_related('group').get(sku=pd_name, group__name=g_name)
                _id = product.id
                if _id in pids:
                    pids.remove(_id)
                not_exists = 0
                twice = 0
                _active = 1 if product.is_active else 0
                if product.price1 + product.price2 == 0:
                    zero_price = 1
            except Product.DoesNotExist:
                _id = None
                not_exists = 1
                twice = 0

            except Product.MultipleObjectsReturned:
                _id = None
                not_exists = 0
                twice = 1

            if r[3].value and '+' in '%s' % (r[3].value,):
                _cache = 1
            elif r[4].value and '+' in '%s' % (r[4].value,):
                _cache = 2
            out_ws.append([
                _id,
                g_name,
                pd_name,
                _cache,
                _active,
                zero_price,
                not_exists,
                twice,
                0
            ])
            print(c)

        if len(pids) == 0:
            return
        out_ws.append([])
        out_ws.append([])

        for p in Product.objects.select_related('group').filter(id__in=pids):
            _cache = None
            zero_price = 1
            if p.price1 > 0:
                _cache = 1
                zero_price = 0
            elif p.price2 > 0:
                zero_price = 0
            d = [
                p.id,
                p.group.name,
                p.sku,
                1 if p.is_active else 0,
                zero_price,
                0,
                0,
                1
            ]
            out_ws.append(d)
        out_fn = os.path.join(settings.BASE_DIR, 'Сверка товаров с базой.xlsx')
        _out_wb.save(out_fn)













