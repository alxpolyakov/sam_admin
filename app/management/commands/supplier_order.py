from django.core.management.base import BaseCommand
from old.models import ZayavkiFromSklad
from ...models import SupplierOrder, SupplierOrderItem, SupplierOrderAccept
from datetime import timedelta
import pytz

TZ = pytz.timezone('Europe/Minsk')


class Command(BaseCommand):
    def handle(self, *args, **options):
        order_id = None
        n = 0
        for z in ZayavkiFromSklad.objects.using('old').order_by('id'):
            if z.nomer_zakaza != order_id:
                ts = z.date.replace(tzinfo=TZ)
                order = SupplierOrder.objects.get_or_create(id=z.nomer_zakaza, defaults=dict(ts=ts))
                order_id = order.id
                if z.oprihodovona:
                    SupplierOrderAccept.objects.create(order=order, ts=ts+timedelta(days=1))
            SupplierOrderItem.objects.create(qty=z.kol, order_id=order.id, item_id=z.id_key)
            n += 1
            print(n)

