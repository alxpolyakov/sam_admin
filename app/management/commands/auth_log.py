from django.core.management.base import BaseCommand
from django.db import connections
from ...models import User, Firm, Position, City, Shop, KeyType, Product
from pytz import timezone
from datetime import datetime

tz = timezone('Europe/Minsk')


class Command(BaseCommand):
    def handle(self, *args, **options):
        old_cur = connections['old'].cursor()
        sids = list(Shop.objects.values_list('id', flat=True))
        uids = list(User.objects.values_list('id', flat=True))
        old_cur.execute('SELECT * FROM log_autorization')
        n = 0
        values = []
        z = 0
        for r in old_cur.fetchall():
            if r[1] not in uids:
                continue
            else:
                user_id = r[1]
            if r[2] not in sids:
                continue
            else:
                shop_id = r[2]
            dt = datetime.now()
            dt = dt.replace(tzinfo=tz)
            if r[3] is not None:
                r3 = r[3].replace(tzinfo=tz)
            else:
                r3 = r[3]
            if r[4] is not None:
                r4 = r[4].replace(tzinfo=tz)
            else:
                r4 = r[4]
            values += [
                    shop_id,
                    user_id,
                    r3,  # logout_ts
                    r4   # login_ts
                ]
            n += 1
            if n % 10000 == 0:
                self.insert_values(values, n)
                n = 0
                z += 1
                print(z)
                values = []

        if len(values) > 0:
            self.insert_values(values, n)
            z += 1
            print(z)
        old_cur.close()

    def insert_values(self, values, n):
        sql = 'INSERT INTO app_authlog (shop_id, user_id, logout_ts, login_ts) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s, %s)'] * n)
        sql = sql.format(fmt)
        cur = connections['default'].cursor()
        cur.execute(sql, values)
        cur.close()

















