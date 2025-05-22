from django.core.management.base import BaseCommand
import argparse
import os

from app.models import Supplier, Product, KeyType
from django.conf import settings
from django.core.management.base import BaseCommand
from openpyxl.reader.excel import load_workbook
from openpyxl import Workbook

class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument(
            'filename',
            help="File must be *.xls",
            type=argparse.FileType('r'),
        )

    def handle(self, *args, **options):
        file_path = os.path.join(
            settings.BASE_DIR,
            options['filename'].name
        )

        wb = load_workbook(filename=file_path)
        sheet = wb.active
        sku_x = {x.sku: ', '.join(x.suppliers.values_list('name', flat=True))
                 for x in Product.objects.order_by('group__name', 'sku')}
        suppliers_x = {x.name: x for x in Supplier.objects.all()}
        products_suppliers = {}
        for i in range(2, sheet.max_row + 1):
            sku = str(sheet.cell(row=i, column=3).value).strip()
            if sku in sku_x:
                products_suppliers[sku] = sku_x[sku]
        wb.close()
        wb = Workbook()
        ws = wb.active
        titles = ['ID', 'Группа', 'Артикул', 'ПОСТАВЩИК']
        for i, s in enumerate(titles):
            ws.cell(1, i+1).value = s
        nr = 2
        for p in Product.objects.order_by('group__name', 'sku').select_related('group'):
            ws.cell(nr, 1).value = p.id
            ws.cell(nr, 2).value = p.group.name
            ws.cell(nr, 3).value = p.sku
            ws.cell(nr, 4).value = ', '.join(p.suppliers.values_list('name', flat=True))
            nr += 1
        wb.save(os.path.join(settings.BASE_DIR, 'Обработанные товары по поставщикам'))





