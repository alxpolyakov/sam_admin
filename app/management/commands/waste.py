from django.core.management.base import BaseCommand
from old.models import LogWork
from django.db.models import Q
from ...models import Order, Waste
import pytz
from datetime import datetime

TZ = pytz.timezone('Europe/Minsk')


class Command(BaseCommand):
    def handle(self, *args, **options):
        n = 0
        for w in LogWork.objects.using('old').filter(Q(kol_brak__gt=0) | Q(kol_vozvrat__gt=0)):
            n += 1
            if w.kol_brak > 0:
                qty = w.kol_brak
                key_qty_dst = 'waste_qty'
                key_qty_src = 'kol_brak'
            elif w.kol_vozvrat > 0:
                qty = w.kol_vozvrat
                key_qty_dst = 'back_qty'
                key_qty_src = 'kol_vozvrat'

            if w.type_work == 'K':
                type_key = 'total1'
            elif w.type_work == 'U':
                type_key = 'total2'

            parent_order = Order.objects.filter(quantity__gte=qty, user_id=w.id_master,
                                                product_id=w.id_work, shop_id=w.id_shop).first()
            if parent_order is None:
                continue
            dt = datetime(w.date.year, w.date.month, w.date.day,
                          w.time.hour, w.time.minute, w.time.second, tzinfo=TZ)
            waste = Waste(order_id=parent_order.id, ts=dt, worker_pen=-w.zp_raba, total1=0, total2=0,
                          waste_qty=0, back_qty=0)
            setattr(waste, key_qty_dst, getattr(w, key_qty_src, 0))
            setattr(waste, type_key, -w.viruchka)
            waste.save()
            print(n)


