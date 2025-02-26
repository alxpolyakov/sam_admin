from django.core.management.base import BaseCommand
from openpyxl import load_workbook
import os
from django.conf import settings
from ...models import KeyType, Product
from django.db import connections


class Command(BaseCommand):
    def handle(self, *args, **options):

        return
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
            try:
                t = KeyType.objects.get(name=r[1].value.strip())
            except:
                print(r[1].value.strip())



