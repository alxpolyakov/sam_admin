from django.core.management.base import BaseCommand
from old.models import ZayavkiFromSklad
from ...models import SupplierOrder, SupplierOrderItem, SupplierOrderAccept, Product
from django.db.utils import IntegrityError
from psycopg2.errors import NumericValueOutOfRange
from datetime import timedelta
import pytz

TZ = pytz.timezone('Europe/Minsk')


class Command(BaseCommand):
    def handle(self, *args, **options):
        order_id = None
        n = 0
        SupplierOrderAccept.objects.all().delete()
        for z in ZayavkiFromSklad.objects.using('old').order_by('id'):
            if z.nomer_zakaza != order_id:
                ts = z.date.replace(tzinfo=TZ)
                order = SupplierOrder.objects.get_or_create(id=z.nomer_zakaza, defaults=dict(ts=ts))[0]
                order_id = order.id
                if z.oprihodovona:
                    SupplierOrderAccept.objects.get_or_create(order=order, defaults={'ts': ts+timedelta(days=1)})
            try:
                SupplierOrderItem.objects.create(qty=z.kol, order_id=order.id, item_id=z.id_key)
            except (Product.DoesNotExist, IntegrityError):
                pass
            except NumericValueOutOfRange:
                print(z.nomer_zakaza)
            n += 1
            print(n)

