from django.core.management.base import BaseCommand
from ...models import KeyType
from openpyxl import load_workbook


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument('filename', nargs='+')

    def handle(self, *args, **options):
        wb = load_workbook(options['filename'][0])
        ws = wb.active
        for r in ws.rows:
            if r[2].value in [None, 'Группа', '* - эти три группы не списываются мастером при выполнении работ']:
                continue
            # print(r[2].value)
            try:
                t = KeyType.objects.get(name=r[2].value.strip())
            except KeyType.DoesNotExist:
                continue
            if r[4].value == '+':
                print(t.name, t.id)
                t.product_type = 'G'
                t.save()

