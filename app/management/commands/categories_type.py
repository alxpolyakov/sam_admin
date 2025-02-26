from django.core.management.base import BaseCommand
from ...models import KeyType, Product
from openpyxl import load_workbook
from django.db.models import F


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument('filename', nargs='+')

    def handle(self, *args, **options):
        wb = load_workbook(options['filename'][0])
        ws = wb.active
        for r in ws.rows:
            if r[2].value in [None, 'Группа', '* - эти три группы не списываются мастером при выполнении работ']:
                continue
            print(r[2].value)
            try:
                t = KeyType.objects.get(name=r[2].value.strip())

                qs = Product.objects.filter(group=t)
            except KeyType.DoesNotExist:
                continue
            except KeyType.MultipleObjectsReturned:
                qs = Product.objects.filter(group__name=r[2].value.strip())
            if r[4].value == '+':
                print(t.name, t.id)
                t.product_type = 'G'
                t.save()
                qs.update(type='G', price1=F('price1')+F('price2'), price1_d=F('price1_d')+F('price2_d'),
                          price1_d2=F('price1_d2')+F('price2_d2'))
                qs.update(price2=0, price2_d=0, price2_d2=0)
            else:
                qs.update(type='S', price2=F('price1') + F('price2'), price2_d=F('price1_d') + F('price2_d'),
                          price2_d2=F('price1_d2') + F('price2_d2'))
                qs.update(price1=0, price1_d=0, price1_d2=0)
                t.product_type = 'S'
                t.save()


