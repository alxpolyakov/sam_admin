from django.core.management.base import BaseCommand
from openpyxl import load_workbook
import os
from django.conf import settings
from ...models import KeyType, Product
from django.db import connections


class Command(BaseCommand):
    def handle(self, *args, **options):
        Product.objects.all().delete()
        old_conn = connections['old']
        old_cur = old_conn.cursor()
        for t in KeyType.objects.all():
            t.name = t.name.strip()
            t.save()

        wb = load_workbook(os.path.join(settings.BASE_DIR, 'Номенклатура_услуги_продажа_по_ГРУППАМ.xlsx'))
        ws = wb.active
        for r in ws.rows:
            if r[1].value == 'Группа':
                continue
            t = KeyType.objects.get(name=r[1].value.strip())
            old_cur.execute('select * FROM keys_sklad where GROUP_ID=%s', (t.id,))
            for x in old_cur.fetchall():
                price1 = 0
                price2 = 0
                price1_d = 0
                price2_d = 0
                price1_d2 = 0
                price2_d2 = 0
                if r[2].value is not None and '+' in r[2].value:
                    price2 = x[5]
                    price2_d = x[3]
                    price2_d2 = x[4]
                else:
                    price1 = x[5]
                    price1_d = x[3]
                    price1_d2 = x[4]
                Product.objects.create(
                    id=x[0],
                    group_id=t.id,
                    sku=x[2],
                    is_active=True if x[8] == 1 else False,
                    stock_qty=x[6],
                    stock_reserve=x[7],
                    stock_only=True if x[9] == 1 else False,
                    price1=price1,
                    price2=price2,
                    price1_d=price1_d,
                    price1_d2=price1_d2,
                    price2_d=price2_d,
                    price2_d2=price2_d2,
                    type='G' if price1 > 0 else 'S',
                    worker_percent=t.percent

                )
                print(t.id, t.name, x[2])



