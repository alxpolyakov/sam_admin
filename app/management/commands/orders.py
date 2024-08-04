from django.core.management.base import BaseCommand
from django.db import connections
from datetime import datetime
from pytz import timezone
from django.db.models import F
from ...models import BANK, CARD, CACHE, User, OrgClient, Product, Order
# from old.models import BeznalCompanies

TZ = timezone('Europe/Minsk')


class Command(BaseCommand):
    data = []
    num_inserts = 0
    pg_cursor = connections['default'].cursor()

    def handle(self, *args, **options):
        firms_x = {}
        mysql_cur = connections['old'].cursor()
        # pg_cur =
        uids = list(User.objects.values_list('id', flat=True))
        pids = list(Product.objects.values_list('id', flat=True))

        service_x = Product.objects.filter(service_id__isnull=False).values_list('service_id', 'id')
        service_x = dict(service_x)

        mysql_cur.execute('SELECT * FROM log_work ORDER BY ID')
        for r in mysql_cur.fetchall():
            r = list(r)
            dt = datetime(r[1].year, r[1].month, r[1].day, r[2].hour, r[2].minute, r[2].second, tzinfo=TZ)
            if r[18] >= 100000000:
                try:
                    client = OrgClient.objects.get(unp=r[18]).id
                except OrgClient.DoesNotExist:
                    client = None
                except OrgClient.MultipleObjectsReturned:
                    client = OrgClient.objects.filter(unp=r[18]).order_by('id').first().id
            elif 0 < r[18] < 100000000:
                try:
                    client = OrgClient.objects.get(id=r[18]).id
                except OrgClient.DoesNotExist:
                    client = None
            else:
                client = None

            if r[11] == 'B':
                payment_type = BANK
            elif r[11] == 'K':
                payment_type = CARD
            elif r[11] == 'N':
                payment_type = CACHE
            else:
                payment_type = None

            if r[5] == 0:
                continue

            total1 = 0
            total2 = 0
            price1 = 0
            price2 = 0
            if r[4] == 'K':
                total1 = r[15]
                price1 = total1 / r[5]
            elif r[5] == 'U':
                total2 = r[15]
                price2 = total2 / r[5]

            row = [
                r[0],  # id
                client,  # client_id
                payment_type,  # payment_type
                dt,  # ts
                total1,
                total2,
                r[8],  # shop_id
                r[9] if r[9] in uids else None,  # user_id
                r[3] if r[3] in pids else None,  # product_id
                r[12],  # price_type
                price1,
                price2,
                r[5],  # quantity
                r[15]  # worker_sub_total
            ]
            self.data.append(row)
            if len(self.data) == 10000:
                self.do_inserts()
        if len(self.data) > 0:
            self.do_inserts()
        goods_pid = list(Product.objects.filter(group__product_type='G').values_list('id', flat=True))
        qs = Order.objects.filter(product_id__in=goods_pid)
        qs.update(type='G', price1=F('price1') + F('price2'))
        qs.update(price2=0)
        service_pid = list(Product.objects.filter(group__product_type='S').values_list('id', flat=True))
        qs = Order.objects.filter(product_id__in=service_pid)
        qs.update(type='S', price2=F('price1') + F('price2'), price1=0)

    def do_inserts(self):
        sql = 'INSERT INTO app_order (id, client_id, payment_type, ts, total1, total2, shop_id, user_id, product_id, ' \
              'price_type, price1, price2, quantity, worker_sub_total) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'] * len(self.data))
        sql = sql.format(fmt)
        values = []
        for r in self.data:
            values += r
        self.pg_cursor.execute(sql, values)
        self.num_inserts += 1
        self.data = []
        print(self.num_inserts)




