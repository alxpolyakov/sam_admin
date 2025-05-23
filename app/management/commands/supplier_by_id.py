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
        wb = load_workbook(filename=file_path)
        sheet = wb.active
        suppliers = {}
        for i in range(2, sheet.max_row + 1):
            pid = int(str(sheet.cell(row=i, column=1).value).strip())
            try:
                #
                product_suppliers = sheet.cell(row=i, column=4).value
                if product_suppliers != 'Кабели, з/у':
                    product_suppliers = product_suppliers.split(", ")
                else:
                    product_suppliers = [product_suppliers]
            except AttributeError:
                product_suppliers = []

            for supplier in product_suppliers:
                if supplier not in suppliers:
                    try:
                        obj, *_ = Supplier.objects.get_or_create(name=supplier)
                        suppliers[supplier] = obj
                    except Supplier.MultipleObjectsReturned:
                        print(supplier)
                        return

            qs = Product.objects.filter(id=pid)
            for product in qs:
                product.suppliers.clear()
                product.suppliers.add(
                    *[suppliers[s] for s in product_suppliers]
                )
                product.save()
                self.stdout.write(
                    f"{pid} - Ok"
                )
            if qs.count() == 0:
                self.stdout.write(
                    self.style.ERROR(f"{pid} - Not found in database")
                )



