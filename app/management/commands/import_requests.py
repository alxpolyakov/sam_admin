from django.core.management.base import BaseCommand
from django.db import connections
from ...models import ProductRequest, ProductRequestItem, Shop, User, Product
from django.utils import timezone


class Command(BaseCommand):
    def handle(self, *args, **options):
        uids = list(User.objects.values_list('id', flat=True))
        sids = list(Shop.objects.values_list('id', flat=True))
        pids = list(Product.objects.values_list('id', flat=True))
        ProductRequestItem.objects.all().delete()
        ProductRequest.objects.all().delete()
        old_cur = connections['old'].cursor()
        old_cur.execute('SHOW COLUMNS FROM zayavki')
        keys = [x[0] for x in old_cur.fetchall()]
        old_cur.execute('SELECT * from zayavki ORDER BY NOMER_ZAKAZA ASC, ID')
        old_num = None
        requests_data = []
        items_data = []
        for _row in old_cur.fetchall():
            r = dict(zip(keys, _row))
            if old_num != r['NOMER_ZAKAZA']:
                ts = r['DATE']
                ts = ts.replace(tzinfo=timezone.utc)
                old_num = r['NOMER_ZAKAZA']
                # req = ProductRequest.objects.create(
                #     id=r['NOMER_ZAKAZA'],
                #     ts=ts,
                #     shop_id=r['ID_SHOP'] if r['ID_SHOP'] in sids else None,
                #     user_id=r['ID_MASTER'] if r['ID_MASTER'] in uids else None,
                #     is_created=True,
                #     mail_log=r['MAIL_REPORT']
                # )
                _d = dict(
                    id=r['NOMER_ZAKAZA'],
                    ts=ts,
                    shop_id=r['ID_SHOP'] if r['ID_SHOP'] in sids else None,
                    user_id=r['ID_MASTER'] if r['ID_MASTER'] in uids else None,
                    is_created=True,
                    mail_log=r['MAIL_REPORT'],
                    is_received=bool(r['OPRIHODOVONA'])
                )
                requests_data.append(
                    list(_d.values())
                )
            if r['ID_KEY'] not in pids:
                continue
            # item = ProductRequestItem.objects.create(
            #     id=r['ID'],
            #     request_id=r['NOMER_ZAKAZA'],
            #     item_id=r['ID_KEY'],
            #     qty=r['KOL'],
            #     is_sent=bool(r['SEND_FROM_SKALD']),
            #     is_received=bool(r['OPRIHODOVONA']),
            #     supplier_notified=bool(r['SEND_TO_PASTOVSCHIK']),
            #     comment=r['COMENT']
            # )
            # print(item.id)
            _d = dict(
                id=r['ID'],
                request_id=r['NOMER_ZAKAZA'],
                item_id=r['ID_KEY'] if r['ID_KEY'] in pids else None,
                qty=r['KOL'],
                is_sent=bool(r['SEND_FROM_SKALD']),
                is_received=bool(r['OPRIHODOVONA']),
                supplier_notified=True,
                comment=r['COMENT']

            )
            items_data.append(list(_d.values()))
        print('INSERTING')
        cur = connections['default'].cursor()
        sql = 'INSERT INTO app_productrequest (id, ts, shop_id, user_id, is_created, mail_log, is_received) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s)'] * len(requests_data))
        sql = sql.format(fmt)
        values = []
        for x in requests_data:
            values += x
        cur.execute(sql, values)
        print('REQUESTS READY')
        sql = 'INSERT INTO app_productrequestitem (id, request_id, item_id, qty, is_sent, ' \
              'is_received, ' \
              'supplier_notified, comment) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s, %s, %s, %s, %s, %s)'] * len(items_data))
        sql = sql.format(fmt)
        values = []
        for x in items_data:
            values += x
        cur.execute(sql, values)
        print('ITEMS READY')
        values = []
        c = 0
        for r in ProductRequest.objects.all():
            values += [r.id, r.shop_id, r.ts]
            c += 1
        sql = 'INSERT INTO app_productrequestdocument (id, shop_id, ts) VALUES {}'
        fmt = ', '.join(['(%s, %s, %s)'] * c)
        sql = sql.format(fmt)
        cur.execute(sql, values)
        print('DOX READY')
        cur.close()


















