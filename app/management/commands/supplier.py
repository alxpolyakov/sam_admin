import argparse
import os

from app.models import Supplier, Product, KeyType
from django.conf import settings
from django.core.management.base import BaseCommand
from openpyxl.reader.excel import load_workbook


class Command(BaseCommand):
    help = "Add a supplier to the product. Parse from xls file"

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
        list_missing = open('missing.txt', 'w')
        list_doubles = open('doubles.txt', 'w')
        wb = load_workbook(filename=file_path)
        sheet = wb.active
        suppliers = {}
        groups_x = {t.name: t.id for t in KeyType.objects.all()}
        for i in range(2, sheet.max_row + 1):
            sku = sheet.cell(row=i, column=3).value.strip()
            product_suppliers = sheet.cell(row=i, column=4).value.split(", ")

            for supplier in product_suppliers:
                if supplier not in suppliers:
                    obj, *_ = Supplier.objects.get_or_create(name=supplier)
                    suppliers[supplier] = obj

            qs = Product.objects.filter(sku=sku)
            for product in qs:
                product.suppliers.clear()
                product.suppliers.add(
                    *[suppliers[s] for s in product_suppliers]
                )
                product.save()
            else:
                self.stdout.write(
                    self.style.ERROR(f"{sku} - Not found in database")
                )
                list_missing.write('%s' % (sku,) + '\r\n')
        list_missing.close()
        list_doubles.close()

